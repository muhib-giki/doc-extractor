from datetime import date
from decimal import Decimal
from pydantic import BaseModel


class LineItem(BaseModel):
    description: str
    # "X | None" = X or None (optional); None = default
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    amount: Decimal                      # no default → required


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


if __name__ == "__main__":
    sample = {
        "vendor_name": "Northwind Office Supplies",
        "invoice_number": "NW-2026-0481",
        "invoice_date": "2026-11-15",          # a string...
        "due_date": "2026-12-15",
        "line_items": [
            {"description": "Printer paper, case (10 reams)", "quantity": "4",
             "unit_price": "42.50", "amount": "170.00"},
            {"description": "Ink cartridges, black", "quantity": "6",
                "unit_price": "28.00", "amount": "168.00"},
        ],
        "subtotal": "457.98", "tax": "34.35", "total": "492.33",
    }

    # ** unpacks the dict into keyword arguments
    bill = InvoiceBill(**sample)
    print(bill)
    # -> <class 'datetime.date'>  2026-11-15
    print(type(bill.invoice_date), bill.invoice_date)
    # -> <class 'decimal.Decimal'> 492.33
    print(type(bill.total), bill.total)
