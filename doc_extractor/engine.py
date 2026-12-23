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


def _get_context_window(model_id: str, default: int = 8192) -> int:
    """Ask the provider for the model's context window; fall back if it isn't exposed."""
    try:
        info = client.models.retrieve(model_id)
        extra = getattr(info, "model_extra", None) or {}
        return getattr(info, "context_window", None) or extra.get("context_window") or default
    except Exception:
        return default


CONTEXT_WINDOW = _get_context_window(MODEL)                      # discovered, not guessed
MAX_OUTPUT_TOKENS = 1000                                         # our choice (also the free-tier per-minute ceiling)
INPUT_TOKEN_BUDGET = CONTEXT_WINDOW - MAX_OUTPUT_TOKENS - 500    # leave headroom


def _estimate_tokens(text: str) -> int:
    """Rough gauge: ~4 characters per token. An estimate, not an exact count."""
    return len(text) // 4


def _call_model(messages: list[dict]) -> str:
    # Guard 1 — input too large for the context window: fail fast, don't even call.
    input_tokens = sum(_estimate_tokens(m["content"]) for m in messages)
    if input_tokens > INPUT_TOKEN_BUDGET:
        raise ValueError(
            f"Input is ~{input_tokens} tokens, over the {INPUT_TOKEN_BUDGET} budget. "
            f"The document is too large for one call — split it, or use a larger-context model."
        )

    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        max_tokens=MAX_OUTPUT_TOKENS,
        response_format={"type": "json_object"},
        messages=messages,
    )
    choice = response.choices[0]

    # Guard 2 — output hit the cap and was cut off: the JSON is incomplete, don't retry it.
    if choice.finish_reason == "length":
        raise RuntimeError(
            f"Model output was truncated at the {MAX_OUTPUT_TOKENS}-token cap. "
            f"The result needs more room — raise MAX_OUTPUT_TOKENS (paid tier) or extract fewer fields at once."
        )
    return choice.message.content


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