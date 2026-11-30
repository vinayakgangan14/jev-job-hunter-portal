"""
FastAPI Server for Vinayak Gangan's JEV Job Hunter & Autonomous Application CRM.
"""

import os
import sys
import json

backend_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(backend_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from fastapi import FastAPI, HTTPException, Body
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from typing import Optional, Dict, Any, List

from jev_engine import JevDecisionEngine
from scraper_hub import ScraperHub
from document_generator import DocumentGenerator
from crm_tracker import CRMTracker
from email_dispatcher import GmailDispatcher

app = FastAPI(
    title="JEV Global Job Hunter & Autonomous Application CRM",
    description="System-One Decision Engine, Freshness Harvester & Auto-Apply for Vinayak Gangan",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

is_vercel = os.environ.get("VERCEL") == "1"

if is_vercel:
    import shutil
    tmp_docs = "/tmp/generated_docs"
    tmp_db = "/tmp/jobs.db"
    tmp_cfg = "/tmp/email_config.json"
    
    os.makedirs(tmp_docs, exist_ok=True)
    
    bundled_db = os.path.join(project_dir, "data", "jobs.db")
    if not os.path.exists(tmp_db) and os.path.exists(bundled_db):
        shutil.copy2(bundled_db, tmp_db)
        
    bundled_cfg = os.path.join(project_dir, "data", "email_config.json")
    if not os.path.exists(tmp_cfg) and os.path.exists(bundled_cfg):
        shutil.copy2(bundled_cfg, tmp_cfg)
        
    docs_dir = tmp_docs
    db_path = tmp_db
    cfg_path = tmp_cfg
else:
    docs_dir = os.path.join(project_dir, "data", "generated_docs")
    db_path = os.path.join(project_dir, "data", "jobs.db")
    cfg_path = os.path.join(project_dir, "data", "email_config.json")

frontend_dir = os.path.join(project_dir, "frontend")
profile_path = os.path.join(backend_dir, "candidate_profile.json")

os.makedirs(docs_dir, exist_ok=True)
os.makedirs(frontend_dir, exist_ok=True)

# Initialize Core Services
jev_engine = JevDecisionEngine()
scraper_hub = ScraperHub()
doc_generator = DocumentGenerator(output_dir=docs_dir)
crm = CRMTracker(db_path=db_path)
mailer = GmailDispatcher(config_path=cfg_path)

def sync_fresh_catalog():
    jobs = scraper_hub.get_all_jobs(include_live=True)
    for job in jobs:
        jev_eval = jev_engine.evaluate_job(job)
        crm.upsert_job(job, jev_eval.to_dict())

# On local development, sync fresh catalog; on Vercel, serve pre-seeded catalog without blocking cold start
if not is_vercel:
    sync_fresh_catalog()

# Mount Static Directories using absolute paths
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
app.mount("/docs_output", StaticFiles(directory=docs_dir), name="docs_output")

@app.get("/")
def get_index():
    index_file = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    public_file = os.path.join(project_dir, "public", "index.html")
    if os.path.exists(public_file):
        return FileResponse(public_file)
    return HTMLResponse("<h1>JEV Job Hunter Portal</h1><p>Loading application...</p>")

@app.get("/api")
def get_api_root():
    return {
        "status": "online",
        "service": "JEV Global Job Hunter & Autonomous Application CRM",
        "version": "2.4.0",
        "candidate": "Vinayak Gangan",
        "endpoints": ["/api/jobs", "/api/profile", "/api/email/config", "/api/stats"]
    }

@app.get("/api/profile")
def get_profile():
    if os.path.exists(profile_path):
        try:
            with open(profile_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "name": "Vinayak Gangan",
        "email": "vinayak.gangan14@gmail.com",
        "phone_nigeria": "+234 904 511 4418",
        "phone_india": "+91 91677 92646",
        "whatsapp": "+91 91677 92646 / +234 904 511 4418",
        "location": "Nigeria",
        "citizenship": "Indian",
        "open_to_relocation": True,
        "current_role": "Operations Manager",
        "company": "Purechem Manufacturing Nigeria Ltd."
    }

@app.get("/api/jobs")
def get_jobs(status: Optional[str] = "ALL", market: Optional[str] = "ALL"):
    return crm.get_all_jobs(status_filter=status, market_filter=market)

@app.get("/api/jobs/{job_id}")
def get_job_detail(job_id: str):
    job = crm.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.post("/api/scrape/run")
def run_scrape_and_jev():
    jobs = scraper_hub.get_all_jobs(include_live=True)
    results = []
    for job in jobs:
        jev_eval = jev_engine.evaluate_job(job)
        crm.upsert_job(job, jev_eval.to_dict())
        results.append({
            "id": job["id"],
            "title": job["title"],
            "days_ago": job.get("days_ago", 0),
            "decision": jev_eval.decision,
            "fit_score": jev_eval.fit_score
        })
    return {"message": f"Successfully evaluated and synced {len(results)} fresh jobs.", "results": results}

@app.post("/api/jobs/custom")
def add_custom_job(job_data: Dict[str, Any] = Body(...)):
    processed_job = scraper_hub.add_custom_job(job_data)
    jev_eval = jev_engine.evaluate_job(processed_job)
    crm.upsert_job(processed_job, jev_eval.to_dict())
    return {
        "job": processed_job,
        "jev_evaluation": jev_eval.to_dict()
    }

@app.post("/api/jobs/{job_id}/generate-docs")
def generate_tailored_documents(job_id: str):
    job = crm.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    jev_eval = job.get("jev_evaluation", {})
    if not jev_eval:
        jev_res = jev_engine.evaluate_job(job)
        jev_eval = jev_res.to_dict()

    cover_letter = doc_generator.generate_cover_letter(job, jev_eval)
    resume = doc_generator.generate_tailored_resume(job, jev_eval)
    paths = doc_generator.save_documents(job_id, cover_letter, resume)

    current_status = job.get("status", "DISCOVERED")
    if current_status in ["DISCOVERED", "JEV_QUALIFIED"]:
        crm.update_status(job_id, "TAILORED", notes="Tailored CV & Cover Letter generated.")

    return {
        "job_id": job_id,
        "cover_letter": cover_letter,
        "resume": resume,
        "file_links": {
            "cover_letter_html": f"/docs_output/{job_id}_cover_letter.html",
            "resume_html": f"/docs_output/{job_id}_resume.html",
            "cover_letter_pdf": f"/docs_output/{job_id}_cover_letter.pdf",
            "resume_pdf": f"/docs_output/{job_id}_resume.pdf",
            "cover_letter_md": f"/docs_output/{job_id}_cover_letter.md",
            "resume_md": f"/docs_output/{job_id}_resume.md"
        }
    }

@app.post("/api/jobs/{job_id}/send-email")
def send_single_application_email(job_id: str):
    job = crm.get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    jev_eval = job.get("jev_evaluation", {})
    cl = doc_generator.generate_cover_letter(job, jev_eval)
    cv = doc_generator.generate_tailored_resume(job, jev_eval)
    paths = doc_generator.save_documents(job_id, cl, cv)

    result = mailer.send_application(
        job,
        cl["markdown"],
        cover_letter_pdf_path=paths["cover_letter_pdf"],
        resume_pdf_path=paths["resume_pdf"]
    )
    if result.get("success"):
        crm.update_status(job_id, "APPLIED", notes=f"Dispatched via Gmail to {job.get('contact_email')}")
        return {"success": True, "message": f"Application email dispatched to {job.get('contact_email')}!"}
    else:
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to send email"))

@app.post("/api/autopilot/run")
def run_autonomous_autopilot():
    sync_fresh_catalog()
    jobs = crm.get_all_jobs()
    cfg = mailer.get_config()
    is_gmail_ready = cfg.get("is_configured", False)

    processed_count = 0
    dispatched_count = 0
    logs = []

    for job in jobs:
        if job.get("status") in ["APPLIED", "INTERVIEW_SCHEDULED", "OFFER_RECEIVED"]:
            continue

        jev = job.get("jev_evaluation", {})
        fit_score = jev.get("fit_score", 0)
        decision = jev.get("decision", "")

        if fit_score >= 70.0 and ("APPLY" in decision):
            processed_count += 1
            cl = doc_generator.generate_cover_letter(job, jev)
            cv = doc_generator.generate_tailored_resume(job, jev)
            paths = doc_generator.save_documents(job["id"], cl, cv)

            if is_gmail_ready:
                send_res = mailer.send_application(
                    job,
                    cl["markdown"],
                    cover_letter_pdf_path=paths["cover_letter_pdf"],
                    resume_pdf_path=paths["resume_pdf"]
                )
                if send_res.get("success"):
                    crm.update_status(job["id"], "APPLIED", notes=f"Autonomous Gmail dispatch to {job.get('contact_email')}")
                    dispatched_count += 1
                    logs.append(f"Auto-Sent: {job['title']} at {job['company']} ({job.get('contact_email')})")
                else:
                    crm.update_status(job["id"], "TAILORED", notes=f"Email dispatch error: {send_res.get('error')}")
                    logs.append(f"Prepared (Send Error): {job['title']} - {send_res.get('error')}")
            else:
                crm.update_status(job["id"], "TAILORED", notes="Tailored documents ready. Awaiting Gmail App Password.")
                logs.append(f"Tailored & Queued: {job['title']} at {job['company']} (Fit {fit_score}%)")

    return {
        "status": "COMPLETED",
        "processed_high_matches": processed_count,
        "dispatched_emails": dispatched_count,
        "gmail_configured": is_gmail_ready,
        "activity_log": logs
    }

@app.get("/api/email/config")
def get_email_config():
    return mailer.get_config()

@app.post("/api/email/config")
def save_email_config(cfg: Dict[str, Any] = Body(...)):
    saved = mailer.save_config(cfg)
    return {"message": "Email settings saved successfully.", "config": saved}

@app.post("/api/email/test")
def test_email_connection():
    res = mailer.test_connection()
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    return res

@app.get("/api/autopilot/outbox")
def get_outbox():
    return mailer.get_outbox_logs()

@app.post("/api/jobs/{job_id}/status")
def update_job_status(job_id: str, payload: Dict[str, Any] = Body(...)):
    new_status = payload.get("status")
    notes = payload.get("notes")
    if not new_status:
        raise HTTPException(status_code=400, detail="Missing status")
    crm.update_status(job_id, new_status, notes)
    return {"message": f"Job {job_id} updated to {new_status}"}

@app.get("/api/jobs/{job_id}/follow-up")
def get_followup_email(job_id: str, stage: int = 1):
    return crm.generate_followup_email(job_id, follow_up_stage=stage)

@app.get("/api/stats")
def get_pipeline_statistics():
    return crm.get_pipeline_summary()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
