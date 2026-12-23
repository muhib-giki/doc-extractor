import csv
import json
from pydantic import BaseModel
from doc_extractor.spec import ExtractionSpec


def _cell(value) -> str:
    """Render one field value as a flat CSV cell."""
    if value is None:
        return ""
    if isinstance(value, list):
        return "; ".join(str(v) for v in value)   # flatten a list into one cell
    return str(value)


def write_csv(results: list[BaseModel], spec: ExtractionSpec, path: str) -> None:
    """Write results to a flat CSV: one row per document, columns from the spec."""
    columns = [f.name for f in spec.fields]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for result in results:
            data = result.model_dump()
            writer.writerow({col: _cell(data.get(col)) for col in columns})


def write_json(results: list[BaseModel], path: str) -> None:
    """Write results to JSON — native, lossless, nesting preserved."""
    payload = [r.model_dump(mode="json") for r in results]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)