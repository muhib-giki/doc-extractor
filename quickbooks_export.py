import csv
import glob
from schema import InvoiceBill
from extract_text import extract_text
from extractor import extract_invoice

QB_COLUMNS = [
    "BillNo", "Vendor", "BillDate", "DueDate", "Currency", "Category", "LineDescription", "LineAmount",
]

def to_quickbooks_rows(bill:InvoiceBill) -> list[dict]:
    """Flatten one bill into QuickBooks import rows (one row per line item)."""
    header = {
        "BillNo": bill.invoice_number or "",
        "Vendor": bill.vendor_name,
        "BillDate": bill.invoice_date.isoformat() if bill.invoice_date else "",
        "DueDate": bill.due_date.isoformat() if bill.due_date else "",
        "Currency": bill.currency,
    }
    rows = []

    for item in bill.line_items:
        rows.append({
            **header,
            "Category": "",
            "LineDescription": item.description,
            "LineAmount": f"{item.amount:.2f}",
        })

    if bill.tax and bill.tax > 0:
        rows.append({
            **header,
            "Category": "",
            "LineDescription": "Sales Tax",
            "LineAmount": f"{bill.tax:.2f}",
        })

    return rows

def write_quickbooks_csv(bills: list[InvoiceBill], path: str) -> None:
    all_rows = []
    for bill in bills:
        all_rows.extend(to_quickbooks_rows(bill))

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=QB_COLUMNS)
        writer.writeheader()
        writer.writerows(all_rows)

if __name__ == "__main__":
    bills = []
    for pdf in sorted(glob.glob("sample_invoices/*.pdf")):
        print(f"Extracting {pdf} ...")
        text = extract_text(pdf)
        bills.append(extract_invoice(text))

    write_quickbooks_csv(bills, "quickbooks_bills.csv")
    print(f"Wrote {len(bills)} bills to quickbooks_bills.csv")