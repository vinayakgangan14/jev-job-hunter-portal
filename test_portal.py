import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))

from jev_engine import JevDecisionEngine
from scraper_hub import ScraperHub
from document_generator import DocumentGenerator
from crm_tracker import CRMTracker
from email_dispatcher import GmailDispatcher

def test_jev_portal():
    print("[TEST 1] Testing JEV System-One Decision Engine with Freshness & Markets...")
    jev = JevDecisionEngine()
    scraper = ScraperHub()
    jobs = scraper.get_seed_market_jobs()

    # Find benchmark jobs
    job_ie = next(j for j in jobs if j["id"] == "JOB-IE-001") # Donegal Ireland Bell Recruitment
    job_in_pass = next(j for j in jobs if j["id"] == "JOB-IN-001") # Navin Fluorine Pune (75-90L)
    job_in_fail = next(j for j in jobs if j["id"] == "JOB-IN-LOW") # Gujarat (35-45L)
    job_stale = next(j for j in jobs if j["id"] == "JOB-EU-STALE") # Stale job (>9d)
    job_ea = next(j for j in jobs if j["id"] == "JOB-EA-001") # Nairobi Kenya (East Africa)

    eval_ie = jev.evaluate_job(job_ie)
    eval_in_pass = jev.evaluate_job(job_in_pass)
    eval_in_fail = jev.evaluate_job(job_in_fail)
    eval_stale = jev.evaluate_job(job_stale)
    eval_ea = jev.evaluate_job(job_ea)

    assert "APPLY" in eval_ie.decision
    assert eval_ie.is_sponsorship_eligible.value == True
    print(" -> Donegal Ireland (Bell Recruitment) test PASSED: Qualified with Sponsorship.")

    assert "APPLY" in eval_in_pass.decision
    assert eval_in_pass.is_salary_eligible.value == True
    print(" -> India > 70L Gate test PASSED: Navin Fluorine 75-90 LPA accepted.")

    assert eval_in_fail.decision == "REJECT_SALARY_BELOW_70L"
    assert eval_in_fail.is_salary_eligible.value == False
    print(" -> India < 70L Gate test PASSED: Gujarat 35-45 LPA rejected.")

    assert eval_stale.decision == "REJECT_STALE_JOB"
    assert eval_stale.is_fresh_posting.value == False
    print(" -> Freshness Gate test PASSED: Stale posting (>9 days) successfully rejected.")

    assert eval_ea.target_market == "EAST_AFRICA"
    assert "APPLY" in eval_ea.decision
    print(" -> East Africa priority test PASSED: Nairobi Kenya high priority.")

    print("\n[TEST 2] Testing Tailored CV & Cover Letter Generator...")
    gen = DocumentGenerator(output_dir="data/generated_docs")
    cl = gen.generate_cover_letter(job_ie, eval_ie.to_dict())
    cv = gen.generate_tailored_resume(job_ie, eval_ie.to_dict())
    paths = gen.save_documents(job_ie["id"], cl, cv)

    assert "six manufacturing units" in cl["markdown"]
    assert "County Donegal" in cl["markdown"]
    assert "Austin" in cv["markdown"]
    assert os.path.exists(paths["cover_letter_html"])
    assert os.path.exists(paths["resume_html"])
    print(" -> Document generation PASSED: Verified markdown, HTML, and candidate metrics.")

    print("\n[TEST 3] Testing Email Dispatcher Configuration & Safety Guardrails...")
    mailer = GmailDispatcher(config_path="data/test_email_cfg.json")
    cfg = mailer.get_config()
    assert cfg["sender_email"] == "vinayak.gangan14@gmail.com"
    assert cfg["daily_send_limit"] == 15
    print(" -> Gmail Dispatcher initialized with safeguards (15/day limit, vinayak.gangan14@gmail.com).")

    print("\nALL VERIFICATION TESTS COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    test_jev_portal()
