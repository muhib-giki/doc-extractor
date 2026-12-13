# Document Extraction Engine

An applied-AI engine that extracts structured, validated data from business
documents and exports it in a usable shape — built for non-technical users.

## What it does
- Reads a document (PDF) and pulls out its text
- Uses an LLM to extract structured fields, validated against a schema (Pydantic)
- Self-corrects on validation errors; retries transient API failures
- Exports the result (CSV)
- Accuracy is measured with an eval harness; the control flow is unit-tested

## Structure
```
doc_extractor/            the engine package
  documents.py            read a document -> text
  schema.py               data models / validation
  engine.py               the LLM extract + validate + self-correct loop
  export.py               write structured output (CSV)
  config.py               (placeholder) central settings/client
  prompt.py               (placeholder) spec-driven prompt building
  spec_generator.py       (placeholder) plain-English -> extraction spec
data/
  samples/                sample documents
  specs/                  saved extraction templates
  ground_truth/           eval labels
evals/field_accuracy.py   field-level accuracy harness
tests/test_engine.py      unit tests
cli.py                    entry point
```

## Run (always from the project root)
```
python cli.py                   # extract the sample invoices -> quickbooks_bills.csv
python -m evals.field_accuracy  # measure field-level accuracy
pytest                          # run the unit tests
```
