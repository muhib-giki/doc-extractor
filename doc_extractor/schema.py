from datetime import date
from decimal import Decimal
from pydantic import BaseModel, create_model
from doc_extractor.spec import ExtractionSpec, FieldType, FieldSpec


class LineItem(BaseModel):
    description: str                     # "X | None" = X or None (optional); None = default
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    amount: Decimal                      # no default -> required
class InvoiceBill(BaseModel):
    vendor_name: str
    invoice_number: str | None = None
    invoice_date: date | None = None
    due_date: date | None = None
    currency: str = "USD"                # default when the invoice doesn't say
    line_items: list[LineItem]           # a list of the nested model above
    subtotal: Decimal | None = None
    tax: Decimal | None = None
    total: Decimal

# Maps each scalar FieldType to the real Python type the generated model uses.
# LIST is absent on purpose — it needs item_type, so it's handled separately.
_PYTHON_TYPES = {
    FieldType.STRING: str,
    FieldType.INTEGER: int,
    FieldType.NUMBER: Decimal,
    FieldType.DATE: date,
    FieldType.BOOLEAN: bool,
}


def _python_type(field: "FieldSpec"):
    """Translate one field's FieldType into a real Python type."""
    if field.type == FieldType.LIST:
        inner = _PYTHON_TYPES[field.item_type]  # e.g. str
        return list[inner]                      # e.g. list[str]
    return _PYTHON_TYPES[field.type]


def build_model(spec: ExtractionSpec) -> type[BaseModel]:
    """Build a Pydantic model class from a spec, at runtime."""
    field_definitions = {}
    for field in spec.fields:
        py_type = _python_type(field)
        if field.required:
            field_definitions[field.name] = (py_type, ...)        # required
        else:
            field_definitions[field.name] = (py_type | None, None)  # optional
    return create_model(spec.name, **field_definitions)
