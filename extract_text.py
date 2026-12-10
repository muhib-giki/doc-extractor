import pdfplumber


def extract_text(path: str) -> str:
    text_parts = []
    with pdfplumber.open(path) as pdf:        # open the PDF; auto-closes after this block
        for page in pdf.pages:                # a PDF is a list of pages
            text_parts.append(page.extract_text() or "")  # None if no text layer → ""
    return "\n".join(text_parts)


if __name__ == "__main__":
    text = extract_text("sample_invoices/invoice_cloudhost.pdf")
    print(text)