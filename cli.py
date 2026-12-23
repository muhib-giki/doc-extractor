import argparse
import glob
from doc_extractor.spec import load_spec
from doc_extractor.pipeline import extract_documents
from doc_extractor.export import write_csv, write_json


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract data from documents using a saved spec."
    )
    parser.add_argument("--spec", required=True, help="path to a saved spec JSON file")
    parser.add_argument("--docs", required=True, help="folder of PDF documents")
    parser.add_argument("--out", default="output", help="output prefix; writes <out>.csv and <out>.json")
    
    args = parser.parse_args()

    spec = load_spec(args.spec)
    paths = sorted(glob.glob(f"{args.docs}/*.pdf"))
    if not paths:
        print(f"No PDFs found in {args.docs}")
        return

    print(f"Extracting {len(paths)} document(s) with spec '{spec.name}'...")
    results = extract_documents(spec, paths)

    ok = [r for r in results if r.ok]
    failed = [r for r in results if not r.ok]

    write_csv([r.data for r in ok], spec, f"{args.out}.csv")
    write_json([r.data for r in ok], f"{args.out}.json")

    print(f"\n{len(ok)} succeeded, {len(failed)} failed")
    for r in failed:
        print(f"  FAILED {r.path}: {r.error}")
    print(f"Wrote {args.out}.csv and {args.out}.json")


if __name__ == "__main__":
    main()