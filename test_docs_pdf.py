import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))

from document_generator import DocumentGenerator
from scraper_hub import ScraperHub
from jev_engine import JevDecisionEngine
from xhtml2pdf import pisa

scraper = ScraperHub()
job = scraper.get_seed_market_jobs()[0]
jev = JevDecisionEngine()
eval_res = jev.evaluate_job(job)

gen = DocumentGenerator()
cl = gen.generate_cover_letter(job, eval_res.to_dict())
cv = gen.generate_tailored_resume(job, eval_res.to_dict())

# Convert to PDF
cl_pdf_path = "data/generated_docs/test_cl.pdf"
cv_pdf_path = "data/generated_docs/test_cv.pdf"

with open(cl_pdf_path, "wb") as f:
    res1 = pisa.CreatePDF(cl["html"], dest=f)

with open(cv_pdf_path, "wb") as f:
    res2 = pisa.CreatePDF(cv["html"], dest=f)

print("Cover letter PDF error count:", res1.err, "Size:", os.path.getsize(cl_pdf_path))
print("Resume PDF error count:", res2.err, "Size:", os.path.getsize(cv_pdf_path))
