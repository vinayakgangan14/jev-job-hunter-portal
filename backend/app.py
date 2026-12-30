"""
FastAPI Server for Vinayak Gangan's JEV Job Hunter & Autonomous Application CRM.
Full support for Vercel Serverless Function deployment and local environments.
"""

import os
import sys
import json
import logging
import shutil
import tempfile
from functools import lru_cache
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

import psycopg
from typing import Optional, Dict, Any, List

backend_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(backend_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from fastapi import FastAPI, HTTPException, Body, APIRouter, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

from jev_engine import JevDecisionEngine
from scraper_hub import ScraperHub
from document_generator import DocumentGenerator
from crm_tracker import CRMTracker
from email_dispatcher import GmailDispatcher

logger = logging.getLogger(__name__)

app = FastAPI(
    title="JEV Global Job Hunter & Autonomous Application CRM",
    description="System-One Decision Engine, Freshness Harvester & Auto-Apply for Vinayak Gangan",
    version="2.4.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

hosted = bool(os.environ.get("VERCEL_ENV"))
is_vercel = hosted or os.environ.get("VERCEL") == "1"


class DatabaseConfigurationError(Exception):
    pass


def _pick_database_url():
    for name in ("DATABASE_URL", "POSTGRES_URL", "SUPABASE_DB_URL", "POSTGRES_PRISMA_URL"):
        value = os.environ.get(name, "").strip()
        if not value:
            continue
        try:
            parts = urlsplit(value)
            if parts.scheme not in ("postgres", "postgresql") or not parts.hostname:
                raise ValueError
            parts.port  # Validate the port before passing the URL to psycopg.
        except ValueError:
            raise DatabaseConfigurationError(f"{name} must contain a PostgreSQL connection URL.") from None
        if hosted and parts.hostname.startswith("db.") and parts.hostname.endswith(".supabase.co"):
            raise DatabaseConfigurationError(f"{name} uses the Supabase direct host. Use the Session pooler URL on Vercel.")
        query = [(key, value) for key, value in parse_qsl(parts.query)
                 if key in ("sslmode", "connect_timeout", "options", "application_name")]
        if not any(key == "sslmode" for key, _ in query):
            query.append(("sslmode", "require"))
        return urlunsplit(parts._replace(query=urlencode(query)))
    if hosted:
        raise DatabaseConfigurationError("DATABASE_URL is missing from this Vercel deployment.")
    return None


@app.exception_handler(DatabaseConfigurationError)
async def database_configuration_error(request: Request, exc: DatabaseConfigurationError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(psycopg.Error)
async def database_error(request: Request, exc: psycopg.Error):
    logger.warning("PostgreSQL failure: %s (SQLSTATE %s)", type(exc).__name__, exc.sqlstate)
    if exc.sqlstate == "42501":
        detail = "PostgreSQL denied permission to access or initialize the portal tables."
    elif exc.sqlstate in ("28P01", "28000") or "password authentication failed" in str(exc).lower():
        detail = "PostgreSQL rejected the database login. Check the pooler username and database password."
    elif isinstance(exc, psycopg.OperationalError):
        detail = "The portal could not connect to PostgreSQL. Check that the Supabase project is active and the pooler host and port match."
    else:
        detail = "PostgreSQL could not complete the request. Check the Vercel function log for the SQLSTATE."
    return JSONResponse(status_code=503, content={"detail": detail})


seed_db = os.path.join(project_dir, "data", "jobs.db")
data_dir = os.environ.get("JEV_DATA_DIR")
if not data_dir:
    if hosted:
        data_dir = "/tmp/jev-portal"
    elif is_vercel:
        data_dir = os.path.join(project_dir, ".jev-data")
    else:
        data_dir = os.path.join(project_dir, "data")

docs_dir = os.path.join(data_dir, "generated_docs")
cfg_path = os.path.join(data_dir, "email_config.json")
db_path = os.path.join(data_dir, "jobs.db")

os.makedirs(data_dir, exist_ok=True)
frontend_dir = os.path.join(project_dir, "frontend")
public_dir = os.path.join(project_dir, "public")
profile_path = os.path.join(backend_dir, "candidate_profile.json")

os.makedirs(docs_dir, exist_ok=True)

# Initialize Core Services
jev_engine = JevDecisionEngine()
scraper_hub = ScraperHub()
doc_generator = DocumentGenerator(output_dir=docs_dir)
mailer = GmailDispatcher(config_path=cfg_path, log_to_file=False)

@lru_cache(maxsize=1)
def get_crm():
    database_url = _pick_database_url()
    if not database_url and not os.path.exists(db_path) and os.path.exists(seed_db):
        with tempfile.NamedTemporaryFile(dir=data_dir) as target, open(seed_db, "rb") as source:
            shutil.copyfileobj(source, target)
            target.flush()
            try:
                os.link(target.name, db_path)
            except FileExistsError:
                pass
    return CRMTracker(db_path=seed_db if database_url else db_path, database_url=database_url)


def sync_fresh_catalog():
    jobs = scraper_hub.get_all_jobs(include_live=True)
    for job in jobs:
        jev_eval = jev_engine.evaluate_job(job)
        get_crm().upsert_job(job, jev_eval.to_dict())

if not is_vercel:
    sync_fresh_catalog()

# Mount Static Directories when running locally
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
elif os.path.exists(os.path.join(public_dir, "static")):
    app.mount("/static", StaticFiles(directory=os.path.join(public_dir, "static")), name="static")

if os.path.exists(docs_dir):
    app.mount("/docs_output", StaticFiles(directory=docs_dir), name="docs_output")

# Middleware: Normalize paths rewritten by Vercel serverless gateway
@app.middleware("http")
async def vercel_path_normalizer(request: Request, call_next):
    from urllib.parse import parse_qsl, urlencode
    qs = request.scope.get("query_string", b"").decode("latin-1")
    if "__p=" in qs:
        pairs = parse_qsl(qs, keep_blank_values=True)
        orig = next((v for k, v in pairs if k == "__p"), None)
        rest = [(k, v) for k, v in pairs if k not in ("__p", "path")]
        if orig:
            if not orig.startswith("/"):
                orig = "/" + orig
            request.scope["path"] = orig
            request.scope["raw_path"] = orig.encode()
            request.scope["query_string"] = urlencode(rest).encode()
            return await call_next(request)
    path = request.scope.get("path", "")
    if path.startswith("/api/index.py/"):
        request.scope["path"] = path[len("/api/index.py"):]
    elif path == "/api/index.py":
        request.scope["path"] = "/api"
    elif path.startswith("/index.py/"):
        request.scope["path"] = path[len("/index.py"):]
    elif path == "/index.py":
        request.scope["path"] = "/"
    return await call_next(request)

# Define APIRouter with all business logic
# Mounting this router at both "" and "/api" ensures endpoints match
# whether Vercel strips the /api prefix or preserves it.
api_router = APIRouter()

@api_router.get("/profile")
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

@api_router.get("/jobs")
def get_jobs(status: Optional[str] = "ALL", market: Optional[str] = "ALL"):
    return get_crm().get_all_jobs(status_filter=status, market_filter=market)

@api_router.get("/jobs/{job_id}")
def get_job_detail(job_id: str):
    job = get_crm().get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@api_router.post("/scrape/run")
def run_scrape_and_jev():
    crm = get_crm()
    try:
        # Remove old unapplied scraped jobs that lack proper contact details or are outside preferred industries.
        removed = crm.prune_irrelevant_jobs(
            lambda j: bool(j.get("contact_email") and "@" in j["contact_email"] and not j["contact_email"].startswith("careers@"))
            and scraper_hub.matches_preferred_industry(j["title"], j["company"], j["description"])
        )
        jobs = scraper_hub.get_all_jobs(include_live=True)
        evaluated = [(job, jev_engine.evaluate_job(job).to_dict()) for job in jobs]
        crm.upsert_jobs(evaluated)
    except psycopg.Error:
        raise
    except Exception:
        logger.exception("Job sync failed")
        raise HTTPException(status_code=503, detail="The portal could not save the job sync. Try again shortly.") from None

    results = [{
        "id": job["id"],
        "title": job["title"],
        "days_ago": job.get("days_ago", 0),
        "decision": evaluation["decision"],
        "fit_score": evaluation["fit_score"],
    } for job, evaluation in evaluated]
    live_count = sum(job.get("source") == "LinkedIn Live Harvester" for job, _ in evaluated)
    parts = [f"Synced {len(results)} jobs ({live_count} live with verified contact & preferred industry)."]
    if removed:
        parts.append(f"Removed {removed} unrelated or no-contact scraped listings.")
    return {"message": " ".join(parts), "results": results, "removed_irrelevant": removed}

@api_router.post("/jobs/custom")
def add_custom_job(job_data: Dict[str, Any] = Body(...)):
    processed_job = scraper_hub.add_custom_job(job_data)
    jev_eval = jev_engine.evaluate_job(processed_job)
    if not processed_job.get("market") or processed_job.get("market") == "UNKNOWN":
        processed_job["market"] = jev_eval.target_market
    get_crm().upsert_job(processed_job, jev_eval.to_dict())
    return {
        "job": processed_job,
        "jev_evaluation": jev_eval.to_dict()
    }

@api_router.post("/jobs/{job_id}/generate-docs")
def generate_tailored_documents(job_id: str):
    job = get_crm().get_job_by_id(job_id)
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
        get_crm().update_status(job_id, "TAILORED", notes="Tailored CV & Cover Letter generated.")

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

@api_router.post("/jobs/{job_id}/send-email")
def send_single_application_email(job_id: str):
    job = get_crm().get_job_by_id(job_id)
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
        get_crm().update_status(job_id, "APPLIED", notes=f"Dispatched via Gmail to {job.get('contact_email')}", sent_entry=result["log"])
        return {
            "success": True,
            "message": f"Application email dispatched to {job.get('contact_email')}!",
            "job": get_crm().get_job_by_id(job_id),
        }
    else:
        if result.get("log"):
            get_crm().log_application_failure(result["log"])
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to send email"))

@api_router.post("/autopilot/run")
def run_autonomous_autopilot():
    sync_fresh_catalog()
    jobs = get_crm().get_all_jobs()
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
                    get_crm().update_status(job["id"], "APPLIED", notes=f"Autonomous Gmail dispatch to {job.get('contact_email')}", sent_entry=send_res["log"])
                    dispatched_count += 1
                    logs.append(f"Auto-Sent: {job['title']} at {job['company']} ({job.get('contact_email')})")
                else:
                    if send_res.get("log"):
                        get_crm().log_application_failure(send_res["log"])
                    get_crm().update_status(job["id"], "TAILORED", notes=f"Email dispatch error: {send_res.get('error')}")
                    logs.append(f"Prepared (Send Error): {job['title']} - {send_res.get('error')}")
            else:
                get_crm().update_status(job["id"], "TAILORED", notes="Tailored documents ready. Awaiting Gmail App Password.")
                logs.append(f"Tailored & Queued: {job['title']} at {job['company']} (Fit {fit_score}%)")

    return {
        "status": "COMPLETED",
        "processed_high_matches": processed_count,
        "dispatched_emails": dispatched_count,
        "gmail_configured": is_gmail_ready,
        "activity_log": logs
    }

@api_router.get("/email/config")
def get_email_config():
    cfg = dict(mailer.get_config())
    cfg.pop("app_password", None)
    return cfg

@api_router.post("/email/config")
def save_email_config(cfg: Dict[str, Any] = Body(...)):
    saved = mailer.save_config(cfg)
    return {"message": "Email settings saved successfully.", "config": saved}

@api_router.post("/email/test")
def test_email_connection():
    res = mailer.test_connection()
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    return res

@api_router.get("/autopilot/outbox")
def get_outbox():
    logs = get_crm().get_outbox_logs()
    if not is_vercel and data_dir == os.path.join(project_dir, "data"):
        logs.extend(mailer.get_outbox_logs())
    return logs[:100]

@api_router.post("/jobs/{job_id}/status")
def update_job_status(job_id: str, payload: Dict[str, Any] = Body(...)):
    new_status = payload.get("status")
    notes = payload.get("notes")
    if not new_status:
        raise HTTPException(status_code=400, detail="Missing status")
    if not get_crm().update_status(job_id, new_status, notes):
        raise HTTPException(status_code=404, detail="Job not found")
    return {"message": f"Job {job_id} updated to {new_status}", "job": get_crm().get_job_by_id(job_id)}

@api_router.get("/jobs/{job_id}/follow-up")
def get_followup_email(job_id: str, stage: int = 1):
    return get_crm().generate_followup_email(job_id, follow_up_stage=stage)

@api_router.get("/stats")
def get_pipeline_statistics():
    return get_crm().get_pipeline_summary()

@api_router.get("/docs_output/{filename}")
def serve_generated_doc(filename: str):
    fpath = os.path.join(docs_dir, filename)
    if os.path.exists(fpath):
        return FileResponse(fpath)
    raise HTTPException(status_code=404, detail="Document not found")

# Include the router twice:
# 1) At prefix="" for requests where Vercel strips /api (e.g., /jobs, /email/config)
# 2) At prefix="/api" for requests where /api is preserved (e.g., /api/jobs, /api/email/config)
app.include_router(api_router, prefix="")
app.include_router(api_router, prefix="/api")

@app.get("/api")
@app.get("/api/")
def get_api_root():
    return {
        "status": "online",
        "service": "JEV Global Job Hunter & Autonomous Application CRM",
        "version": "2.4.0",
        "candidate": "Vinayak Gangan",
        "phone_nigeria": "+234 904 511 4418",
        "phone_india_whatsapp": "+91 91677 92646",
        "endpoints": ["/api/jobs", "/api/profile", "/api/email/config", "/api/stats"]
    }

@app.get("/")
def get_index():
    public_file = os.path.join(public_dir, "index.html")
    if os.path.exists(public_file):
        return FileResponse(public_file)
    index_file = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return HTMLResponse("<h1>JEV Job Hunter Portal</h1><p>Loading application...</p>")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
