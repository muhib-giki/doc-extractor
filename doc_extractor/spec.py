from enum import Enum
from pydantic import BaseModel, field_validator, model_validator
from pathlib import Path


class FieldType(str, Enum):
    """The set of field types the engine can build and validate."""
    STRING = "string"
    INTEGER = "integer"
    # decimal values — money, quantities (maps to Decimal later)
    NUMBER = "number"
    DATE = "date"
    BOOLEAN = "boolean"
    LIST = "list"         # a list of items; item_type says of what


class FieldSpec(BaseModel):
    """One field the user wants extracted."""
    name: str                            # becomes the output key — must be a safe identifier
    type: FieldType
    description: str = ""                # natural-language hint for the LLM
    required: bool = True
    item_type: FieldType | None = None   # only used when type == LIST

    @field_validator("name")
    @classmethod
    def _valid_identifier(cls, v: str) -> str:
        if not v.isidentifier():
            raise ValueError(
                f"field name {v!r} must be a valid identifier "
                f"(letters, digits, underscores; no spaces, not starting with a digit)"
            )
        return v

    @model_validator(mode="after")
    def _check_item_type(self):
        if self.type == FieldType.LIST and self.item_type is None:
            raise ValueError(
                f"field {self.name!r} is a list but declares no item_type")
        if self.type != FieldType.LIST and self.item_type is not None:
            raise ValueError(
                f"field {self.name!r} declares item_type but is not a list")
        if self.item_type == FieldType.LIST:
            raise ValueError(
                f"field {self.name!r}: lists of lists are not supported")
        return self


class ExtractionSpec(BaseModel):
    """A reusable template: what to extract from one kind of document."""
    name: str                   # e.g. "resume", "receipt"
    description: str = ""       # overall guidance, applied to the whole document
    fields: list[FieldSpec]

    @field_validator("fields")
    @classmethod
    def _non_empty_and_unique(cls, v: list[FieldSpec]) -> list[FieldSpec]:
        if not v:
            raise ValueError("a spec must define at least one field")
        names = [f.name for f in v]
        duplicates = sorted({n for n in names if names.count(n) > 1})
        if duplicates:
            raise ValueError(f"duplicate field names: {duplicates}")
        return v


def save_spec(spec: ExtractionSpec, path: str) -> None:
    """Write a spec to a JSON file (generate once, reuse forever)."""
    Path(path).write_text(spec.model_dump_json(indent=2), encoding="utf-8")


def load_spec(path: str) -> ExtractionSpec:
    """Load and validate a spec from a JSON file."""
    return ExtractionSpec.model_validate_json(Path(path).read_text(encoding="utf-8"))