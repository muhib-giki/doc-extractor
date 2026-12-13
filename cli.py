"""Command-line entry point. Run from the project root:  python cli.py"""
import glob
from doc_extractor.documents import extract_text
from doc_extractor.engine import extract_invoice
from doc_extractor.export import write_quickbooks_csv


def main() -> None:
    bills = []
    for pdf in sorted(glob.glob("data/samples/*.pdf")):
        print(f"Extracting {pdf} ...")
        text = extract_text(pdf)
        bills.append(extract_invoice(text))

    write_quickbooks_csv(bills, "quickbooks_bills.csv")
    print(f"Wrote {len(bills)} bills to quickbooks_bills.csv")


if __name__ == "__main__":
    main()
