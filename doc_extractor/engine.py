import os
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import ValidationError, BaseModel          # add BaseModel
from doc_extractor.schema import InvoiceBill, build_model  # add build_model
from doc_extractor.spec import ExtractionSpec             # new
from doc_extractor.prompt import build_prompt             # new

load_dotenv()

MAX_FIX_ATTEMPTS = 2  # how many times to let the model fix a validation error

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
    # auto-retry transient API errors (rate limits, timeouts) with backoff
    max_retries=3,
    timeout=30,      # seconds per request
)

MODEL = "qwen/qwen3.8-27b"

SYSTEM_PROMPT = """You extract structured data from vendor invoices for bookkeeping.
Return ONLY a JSON object with exactly these fields (no prose, no markdown):
{
  "vendor_name": string,
  "invoice_number": string or null,
  "invoice_date": "YYYY-MM-DD" or null,
  "due_date": "YYYY-MM-DD" or null,
  "currency": string (e.g. "USD"),
  "line_items": [
    {"description": string, "quantity": number or null,
     "unit_price": number or null, "amount": number}
  ],
  "subtotal": number or null,
  "tax": number or null,
  "total": number
}
Use null for anything not present on the invoice. Amounts must be plain numbers with no currency symbols or commas."""


def _call_model(messages: list[dict]) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        max_tokens=1000,
        response_format={"type": "json_object"},
        messages=messages,
    )
    return response.choices[0].message.content


def extract_invoice(text: str, call_model=_call_model) -> InvoiceBill:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Invoice text:\n\n{text}"},
    ]
    last_error: ValidationError | None = None
    for attempt in range(MAX_FIX_ATTEMPTS + 1):
        # call via the injected function
        raw = call_model(messages)
        try:
            return InvoiceBill.model_validate_json(raw)
        except ValidationError as e:
            last_error = e
            print(
                f"  [validation failed on attempt {attempt + 1}, asking model to fix...]")
            messages.append({"role": "assistant", "content": raw})
            messages.append({
                "role": "user",
                "content": (
                    f"That JSON failed validation with these errors:\n{e}\n\n"
                    f"Return a corrected JSON object that fixes them. Output only JSON."
                ),
            })
    raise RuntimeError(
        f"Extraction failed after {MAX_FIX_ATTEMPTS + 1} attempts. Last error:\n{last_error}")


def extract(spec: ExtractionSpec, text: str, call_model=_call_model) -> BaseModel:
    """Extract structured data from `text` according to `spec` — the general engine."""
    Model = build_model(spec)          # the validator, generated from the spec
    # the instructions, generated from the same spec
    system_prompt = build_prompt(spec)

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Document text:\n\n{text}"},
    ]
    last_error: ValidationError | None = None
    for attempt in range(MAX_FIX_ATTEMPTS + 1):
        raw = call_model(messages)
        try:
            return Model.model_validate_json(raw)
        except ValidationError as e:
            last_error = e
            print(
                f"  [validation failed on attempt {attempt + 1}, asking model to fix...]")
            messages.append({"role": "assistant", "content": raw})
            messages.append({
                "role": "user",
                "content": (
                    f"That JSON failed validation with these errors:\n{e}\n\n"
                    f"Return a corrected JSON object that fixes them. Output only JSON."
                ),
            })
    raise RuntimeError(
        f"Extraction failed after {MAX_FIX_ATTEMPTS + 1} attempts. Last error:\n{last_error}")
