import os
from openai import OpenAI
from dotenv import load_dotenv
from schema import InvoiceBill
from extract_text import extract_text

load_dotenv()

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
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

def extract_invoice(text: str) -> InvoiceBill:
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        response_format={"type":"json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Invoice text:\n\n{text}"},
        ],
        )
    
    raw = response.choices[0].message.content   # the model's JSON string
    return InvoiceBill.model_validate_json(raw)  # parse + validate → typed InvoiceBill (or ValidationError)

if __name__ == "__main__":
    text = extract_text("sample_invoices/invoice_cloudhost.pdf")
    bill = extract_invoice(text)
    print(bill.model_dump_json(indent=2))