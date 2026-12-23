from doc_extractor.spec import ExtractionSpec, FieldType
from doc_extractor.engine import _call_model, complete_structured

# Allowed types, listed straight from the enum so this prompt can't drift out of sync.
_ALLOWED_TYPES = ", ".join(t.value for t in FieldType)

# GENERATOR_SYSTEM_PROMPT = f"""You design extraction specs for a document-extraction engine.
# Given a user's description (and optionally a sample document), produce a JSON spec
# describing what fields to extract.

# Return ONLY a JSON object (no prose, no markdown) with this exact shape:
# {{
#   "name": "a short snake_case name for the document type, e.g. resume or invoice",
#   "description": "a one-sentence summary of what is being extracted",
#   "fields": [
#     {{
#       "name": "snake_case field name (letters, digits, underscores; no spaces)",
#       "type": "one of: {_ALLOWED_TYPES}",
#       "description": "a short hint describing this field",
#       "required": true,
#       "item_type": "only for type 'list': the type of each item, one of the same options"
#     }}
#   ]
# }}

# Rules:
# - Field names MUST be valid identifiers: snake_case, no spaces, not starting with a digit.
# - Use "number" for decimal or money values, "integer" for whole counts.
# - For a list field, set "type" to "list" and "item_type" to the element's type.
# - Omit "item_type" for non-list fields.
# - Mark required=true only for fields almost always present; otherwise required=false.
# - If a sample document is provided, propose fields that match what it actually contains.
# """

GENERATOR_SYSTEM_PROMPT = f"""You design extraction specs for a document-extraction engine.
Given a user's description (and optionally a sample document), produce a COMPACT JSON spec
describing what fields to extract.

Return ONLY a JSON object (no prose, no markdown) with this shape:
{{
  "name": "short snake_case document type, e.g. w2 or invoice",
  "description": "one short sentence",
  "fields": [
    {{"name": "snake_case_name", "type": "one of: {_ALLOWED_TYPES}", "description": "a few words", "required": true}}
  ]
}}

Rules:
- Include ONLY the fields the user asked for or that are clearly essential. Do NOT list every field in the document.
- Keep each "description" to a short phrase (under 8 words).
- Field names MUST be valid identifiers: snake_case, no spaces, not starting with a digit.
- Use "number" for decimal or money values, "integer" for whole counts.
- Add "item_type" (one of the same types) ONLY when a field's type is "list"; omit it otherwise.
- Mark required=true only for fields almost always present; otherwise required=false.
"""

def generate_spec(description: str, document_text: str | None = None, call_model=_call_model) -> ExtractionSpec:
    user_content = f"Description of what to extract:\n{description}"
    if document_text:
        user_content += f"\n\nSample document:\n{document_text}"

    messages = [
        {"role": "system", "content": GENERATOR_SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
    return complete_structured(messages, ExtractionSpec, call_model)
