import io
import pdfplumber


def extract_text_from_bytes(data: bytes) -> str:
    """Read a PDF's text layer from raw bytes (e.g. an upload)."""
    text_parts = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")
    return "\n".join(text_parts)


def extract_text(path: str) -> str:
    """Read a PDF's text layer from a file path."""
    with open(path, "rb") as f:
        return extract_text_from_bytes(f.read())