# try_builder.py — a scratch script to watch the spec -> model machinery work.
# Run from the project root:  python try_builder.py

from pydantic import ValidationError

from doc_extractor.spec import ExtractionSpec, FieldSpec
from doc_extractor.schema import build_model
from doc_extractor.engine import extract
from doc_extractor.spec_generator import generate_spec

# 1) Describe what we want to extract. This is pure data — all from spec.py.
resume_spec = ExtractionSpec(
    name="resume",
    description="Key facts from a candidate's resume.",
    fields=[
        FieldSpec(name="candidate_name", type="string",
                  description="full name of the applicant"),
        FieldSpec(name="years_experience", type="number", required=False,
                  description="total years of professional experience"),
        FieldSpec(name="skills", type="list", item_type="string", required=False,
                  description="technical skills listed"),
    ],
)

# # 2) Build a real Pydantic model class from that spec. This is schema.py's job.
# Resume = build_model(resume_spec)
# # 3) Look at what got built — the fields of the class nobody hand-wrote.
# print("=== Generated model:", Resume.__name__, "===")
# for name, info in Resume.model_fields.items():
#     print(f"  {name:18} type={info.annotation}  required={info.is_required()}")

# # 4) Feed it GOOD data — exactly what the LLM would hand back: a JSON string.
# print("\n=== Valid data ===")
# good_json = '''
# {
#   "candidate_name": "Sarah Chen",
#   "years_experience": 8,
#   "skills": ["Python", "React", "AWS"]
# }
# '''
# candidate = Resume.model_validate_json(good_json)
# print(candidate)
# print("years_experience came back as a", type(
#     candidate.years_experience).__name__)

# # 5) Feed it BAD data — a required field missing — and watch validation fire.
# print("\n=== Invalid data (missing required candidate_name) ===")
# try:
#     Resume.model_validate_json('{"years_experience": 8}')
# except ValidationError as e:
#     print("Rejected, as expected:")
#     print(e)

# # 6) Try to build a BAD spec — watch spec.py's own validator reject it.
# print("\n=== Invalid spec (field name with a space) ===")
# try:
#     FieldSpec(name="years experience", type="number")
# except ValidationError as e:
#     print("Spec rejected, as expected:")
#     print(e)

# 7) The general engine — a REAL extraction on a non-invoice document.
#    (Makes one Groq API call.)

# resume_text = """
# Sarah Chen
# Senior Software Engineer

# Experience: 8 years building web applications.
# Skills: Python, React, AWS, PostgreSQL
# """

# print("\n=== Real extraction with the general engine ===")
# result = extract(resume_spec, resume_text)
# print(result)
# print(result.model_dump())

print("\n=== Generate a spec from plain English ===")
proposed = generate_spec(
    "From resumes, get the candidate's name, their years of experience, where does he live"
    "and their skills."
)
print(proposed.model_dump_json(indent=2))