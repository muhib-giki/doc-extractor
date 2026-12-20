from pydantic import ValidationError
from doc_extractor.spec import ExtractionSpec, FieldType
from doc_extractor.engine import _call_model, MAX_FIX_ATTEMPTS

# Allowed types, listed straight from the enum so this prompt can't drift out of sync.
_ALLOWED_TYPES = ", ".join(t.value for t in FieldType)

GENERATOR_SYSTEM_PROMPT = f"""You design extraction specs for a document-extraction engine.
Given a user's description (and optionally a sample document), produce a JSON spec
describing what fields to extract.

Return ONLY a JSON object (no prose, no markdown) with this exact shape:
{{
  "name": "a short snake_case name for the document type, e.g. resume or invoice",
  "description": "a one-sentence summary of what is being extracted",
  "fields": [
    {{
      "name": "snake_case field name (letters, digits, underscores; no spaces)",
      "type": "one of: {_ALLOWED_TYPES}",
      "description": "a short hint describing this field",
      "required": true,
      "item_type": "only for type 'list': the type of each item, one of the same options"
    }}
  ]
}}

Rules:
- Field names MUST be valid identifiers: snake_case, no spaces, not starting with a digit.
- Use "number" for decimal or money values, "integer" for whole counts.
- For a list field, set "type" to "list" and "item_type" to the element's type.
- Omit "item_type" for non-list fields.
- Mark required=true only for fields almost always present; otherwise required=false.
- If a sample document is provided, propose fields that match what it actually contains.
"""

def generate_spec(description: str, document_text: str | None = None, call_model=_call_model) -> ExtractionSpec:
    """Turn plain English (and an optional sample document) into a validated spec."""
    user_content = f"Description of what to extract:\n{description}"
    if document_text:
        user_content += f"\n\nSample document:\n{document_text}"

    messages = [
        {"role": "system", "content": GENERATOR_SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]

    last_error: ValidationError | None = None

    for attempt in range(MAX_FIX_ATTEMPTS + 1):
        raw = call_model(messages)
        try:
            return ExtractionSpec.model_validate_json(raw)
        except ValidationError as e:
            last_error = e
            print(f"  [spec validation failed on attempt {attempt + 1}, asking model to fix...]")
            messages.append({"role": "assistant", "content": raw})
            messages.append({
                "role": "user",
                "content": (
                    f"That spec JSON failed validation with these errors:\n{e}\n\n"
                    f"Return a corrected JSON spec that fixes them. Output only JSON."
                ),
            })
    raise RuntimeError(
        f"Spec generation failed after {MAX_FIX_ATTEMPTS + 1} attempts. Last error:\n{last_error}")

