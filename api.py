from pydantic import BaseModel
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from doc_extractor.documents import extract_text_from_bytes
from doc_extractor.spec_generator import generate_spec
from doc_extractor.spec import ExtractionSpec
from doc_extractor.engine import extract

app = FastAPI(title="Document Extraction API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],  # the Vite dev server
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/generate-spec", response_model=ExtractionSpec)
def generate_spec_endpoint(description: str = Form(...), file: UploadFile = File(...)):
    data = file.file.read()                  # raw bytes of the uploaded PDF
    text = extract_text_from_bytes(data)     # PDF -> text
    spec = generate_spec(description, document_text=text)
    return spec                              # Pydantic model -> JSON automatically

@app.post("/extract")
def extract_endpoint(spec_json: str = Form(...), file: UploadFile = File(...)):
    spec = ExtractionSpec.model_validate_json(spec_json)   # parse + validate the incoming spec
    data = file.file.read()
    text = extract_text_from_bytes(data)
    result = extract(spec, text)
    return result.model_dump(mode="json")                 # dynamic shape -> plain dict -> JSON