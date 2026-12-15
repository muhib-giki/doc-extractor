from doc_extractor.spec import ExtractionSpec, FieldSpec, FieldType
# How to describe each scalar type to the LLM — in words it will follow, and in a form our validator will accept.

_TYPE_PHRASES = {
    FieldType.STRING: "a string",
    FieldType.INTEGER: "an integer (a whole number, no decimal point)",
    FieldType.NUMBER: "a number (digits and an optional decimal point only — no currency symbols, no commas)",
    FieldType.DATE: 'a date formatted as "YYYY-MM-DD"',
    FieldType.BOOLEAN: "true or false",
}


def _describe_type(field: FieldSpec) -> str:
    """Phrase this field's type for the LLM."""
    if field.type == FieldType.LIST:
        inner = _TYPE_PHRASES[field.item_type]
        return f"a list where each item is {inner}"
    return _TYPE_PHRASES[field.type]


def _describe_field(field: FieldSpec) -> str:
    """Render one field as a single instruction line."""
    type_phrase = _describe_type(field)
    requirement = "required" if field.required else "optional — use null if not present"
    line = f'- "{field.name}": {type_phrase} ({requirement})'
    if field.description:
        line += f" — {field.description}"
    return line


def build_prompt(spec: ExtractionSpec) -> str:
    """Generate the system prompt that tells the LLM what to extract, from a spec."""
    field_lines = "\n".join(_describe_field(f) for f in spec.fields)
    intro = spec.description or "Extract the following fields from the document."
    return (
        "You extract structured data from documents.\n"
        f"{intro}\n\n"
        "Return ONLY a JSON object (no prose, no markdown) with exactly these fields:\n"
        f"{field_lines}\n\n"
        "Rules:\n"
        "- Use null for any optional field whose value is not present in the document.\n"
        "- Do not invent values. Extract only what the document actually states.\n"
        "- Numbers must be plain: no currency symbols, no thousands separators."
    )
