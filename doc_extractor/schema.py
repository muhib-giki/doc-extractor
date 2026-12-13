from datetime import date
from decimal import Decimal
from pydantic import BaseModel


class LineItem(BaseModel):
    description: str
    quantity: Decimal | None = None      # "X | None" = X or None (optional); None = default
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
