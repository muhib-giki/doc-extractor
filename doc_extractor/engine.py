import os
from openai import OpenAI
from dotenv import load_dotenv
from typing import TypeVar
from pydantic import ValidationError, BaseModel
from doc_extractor.schema import build_model
from doc_extractor.spec import ExtractionSpec
from doc_extractor.prompt import build_prompt

load_dotenv()

M = TypeVar("M", bound=BaseModel)
MAX_FIX_ATTEMPTS = 2  # how many times to let the model fix a validation error

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
    max_retries=3,   # auto-retry transient API errors (rate limits, timeouts) with backoff
    timeout=30,      # seconds per request
)

MODEL = "qwen/qwen3.8-27b"


def _call_model(messages: list[dict]) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        max_tokens=1000,
        response_format={"type": "json_object"},
        messages=messages,
    )
    return response.choices[0].message.content


def complete_structured(messages: list[dict], model: type[M], call_model=_call_model) -> M:
    """Call the LLM and validate its JSON into `model`, self-correcting on failure."""
    last_error: ValidationError | None = None
    for attempt in range(MAX_FIX_ATTEMPTS + 1):
        raw = call_model(messages)
        try:
            return model.model_validate_json(raw)
        except ValidationError as e:
            last_error = e
            print(f"  [validation failed on attempt {attempt + 1}, asking model to fix...]")
            messages = messages + [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": (
                    f"That JSON failed validation with these errors:\n{e}\n\n"
                    "Return a corrected JSON object that fixes them. Output only JSON."
                )},
            ]
    raise RuntimeError(
        f"Extraction failed after {MAX_FIX_ATTEMPTS + 1} attempts. Last error:\n{last_error}")


def extract(spec: ExtractionSpec, text: str, call_model=_call_model) -> BaseModel:
    """Extract structured data from `text` according to `spec` — the general engine."""
    model = build_model(spec)
    system_prompt = build_prompt(spec)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Document text:\n\n{text}"},
    ]
    return complete_structured(messages, model, call_model)
