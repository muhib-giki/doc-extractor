import json
from decimal import Decimal, InvalidOperation
from extract_text import extract_text
from extractor import extract_invoice

SCALAR_FIELDS = ["vendor_name", "invoice_number", "invoice_date",
                 "due_date", "currency", "subtotal", "tax", "total",]


def values_match(expected, actual) -> bool:
    if expected is None and actual is None:
        return True
    if expected is None or actual is None:
        return False
    # money: compare numerically ("170" == "170.00")
    try:
        return Decimal(str(expected)) == Decimal(str(actual))
    except InvalidOperation:
        pass
    # dates/text
    return str(expected).strip().lower() == str(actual).strip().lower()


def evaluate(ground_truth: dict) -> None:
    correct = {f: 0 for f in SCALAR_FIELDS}
    total = {f: 0 for f in SCALAR_FIELDS}
    line_count_correct = 0
    # print(f"ground_truth: {ground_truth}")

    for filename, expected in ground_truth.items():
        text = extract_text(f"sample_invoices/{filename}")
        bill = extract_invoice(text)
        for f in SCALAR_FIELDS:
            exp = expected.get(f)
            act = getattr(bill, f)  # read the attribute whose NAME is in f
            total[f] += 1
            if values_match(exp, act):
                correct[f] += 1
            else:
                print(
                    f"  MISMATCH  {filename}  {f}: expected={exp!r}  got={act!r}")

        if len(bill.line_items) == expected.get("line_item_count"):
            line_count_correct += 1

    print("\n=== Field accuracy ===")
    for f in SCALAR_FIELDS:
        acc = correct[f] / total[f] * 100
        print(f"  {f:16} {correct[f]}/{total[f]}  {acc:5.0f}%")
    n = len(ground_truth)
    print(f"  {'line_item_count':16} {line_count_correct}/{n}  {line_count_correct/n*100:5.0f}%")


if __name__ == "__main__":
    with open("ground_truth.json", encoding="utf-8") as f:
        gt = json.load(f)

    evaluate(gt)
