from dataclasses import dataclass
from pydantic import BaseModel
from doc_extractor.spec import ExtractionSpec
from doc_extractor.documents import extract_text
from doc_extractor.engine import extract

@dataclass
class DocResult:
    """The outcome of trying to extract one document."""
    path: str
    data: BaseModel | None      # the extracted object, or None if it failed
    error: str | None           # the error message, or None if it succeeded

    @property
    def ok(self) -> bool:
        return self.error is None

def extract_documents(spec: ExtractionSpec, paths: list[str]) -> list[DocResult]:
    """Extract every document in `paths`. One bad file can't stop the batch."""
    results: list[DocResult] = []
    for path in paths:
        try:
            text = extract_text(path)
            data = extract(spec, text)
            results.append(DocResult(path=path, data=data, error=None))
        except Exception as e:
            results.append(DocResult(path=path, data=None, error=str(e)))
    return results
