# import glob
# from doc_extractor.spec_generator import generate_spec
# from doc_extractor.pipeline import extract_documents
# from doc_extractor.export import write_csv, write_json

# # One spec, generated once, reused for the whole batch.
# spec = generate_spec(
#     "From an invoice, get the vendor name, invoice number, invoice date, and total amount."
# )

# paths = sorted(glob.glob("data/samples/*.pdf"))     # the batch of documents
# results = extract_documents(spec, paths)            # survives any per-doc failure

# ok = [r for r in results if r.ok]
# failed = [r for r in results if not r.ok]

# print(f"\n{len(ok)} succeeded, {len(failed)} failed")
# for r in failed:
#     print(f"  FAILED {r.path}: {r.error}")

# write_csv([r.data for r in ok], spec, "output.csv")
# write_json([r.data for r in ok], "output.json")
# print("Wrote output.csv and output.json")

import glob
from doc_extractor.documents import extract_text
from doc_extractor.spec_generator import generate_spec
from doc_extractor.engine import extract
from doc_extractor.export import write_csv, write_json

# 1. read the uploaded W-2
path = glob.glob("data/w2_samples/*.pdf")[0]
text = extract_text(path)

# 2. generate the spec from a plain-English ask + the actual document
spec = generate_spec(
    "I process W-2 forms. Extract the key fields a bookkeeper needs: "
    "the employee and employer identity, and the wage and tax amounts.",
    document_text=text,
)
print("=== generated spec ===")
print(spec.model_dump_json(indent=2))

# 3. extract using that generated spec
result = extract(spec, text)
print("\n=== extracted data ===")
print(result.model_dump())

# 4. write the files
write_csv([result], spec, "w2_output.csv")
write_json([result], "w2_output.json")
print("\nWrote w2_output.csv and w2_output.json")