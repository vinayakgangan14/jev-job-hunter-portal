"""
Application CRM & Lifecycle Tracker for Vinayak Gangan.
Persists evaluated jobs, application statuses, tailored document links,
and generates automated follow-up communications.
"""

import sqlite3
import json
import datetime
from typing import List, Dict, Any, Optional

class CRMTracker:
    def __init__(self, db_path: str = "data/jobs.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS job_applications (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    company TEXT NOT NULL,
                    location TEXT NOT NULL,
                    market TEXT NOT NULL,
                    salary TEXT,
                    contact_person TEXT,
                    contact_email TEXT,
                    source TEXT,
                    url TEXT,
                    description TEXT,
                    jev_evaluation TEXT,
                    status TEXT DEFAULT 'DISCOVERED',
                    applied_date TEXT,
                    follow_up_due_date TEXT,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def upsert_job(self, job: Dict[str, Any], jev_eval: Optional[Dict[str, Any]] = None, status: Optional[str] = None):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            title_norm = job.get("title", "").strip().lower()
            company_norm = job.get("company", "").strip().lower()
            url_norm = job.get("url", "").strip()

            # Check if job exists by ID, by (title + company), or by URL
            cursor.execute("""
                SELECT id, status, jev_evaluation FROM job_applications 
                WHERE id = ? 
                   OR (LOWER(TRIM(title)) = ? AND LOWER(TRIM(company)) = ?)
                   OR (? != '' AND url = ?)
            """, (job["id"], title_norm, company_norm, url_norm, url_norm))
            row = cursor.fetchone()

            if row:
                actual_id = row[0]
                prev_status = row[1]
                # Preserve APPLIED / INTERVIEW statuses so candidate never re-applies or loses state
                if prev_status in ["APPLIED", "INTERVIEW_SCHEDULED", "OFFER_RECEIVED"]:
                    new_status = prev_status
                else:
                    new_status = status or prev_status
                jev_json = json.dumps(jev_eval) if jev_eval else (row[2] or "{}")
            else:
                actual_id = job["id"]
                new_status = status or "DISCOVERED"
                if jev_eval:
                    dec = jev_eval.get("decision", "")
                    if dec.startswith("APPLY") or "AUTOPILOT" in dec:
                        new_status = "JEV_QUALIFIED"
                    elif dec.startswith("REJECT"):
                        new_status = "FILTERED_OUT"
                jev_json = json.dumps(jev_eval) if jev_eval else "{}"

            cursor.execute("""
                INSERT INTO job_applications (
                    id, title, company, location, market, salary,
                    contact_person, contact_email, source, url, description,
                    jev_evaluation, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    company = excluded.company,
                    location = excluded.location,
                    market = excluded.market,
                    salary = excluded.salary,
                    contact_person = excluded.contact_person,
                    contact_email = excluded.contact_email,
                    source = excluded.source,
                    url = excluded.url,
                    description = excluded.description,
                    jev_evaluation = excluded.jev_evaluation,
                    status = excluded.status
            """, (
                actual_id, job.get("title", ""), job.get("company", ""),
                job.get("location", ""), job.get("market", "UNKNOWN"), job.get("salary", ""),
                job.get("contact_person", ""), job.get("contact_email", ""),
                job.get("source", ""), job.get("url", ""), job.get("description", ""),
                jev_json, new_status
            ))
            conn.commit()

    def get_all_jobs(self, status_filter: Optional[str] = None, market_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = "SELECT * FROM job_applications WHERE 1=1"
            params = []
            
            if status_filter and status_filter != "ALL":
                query += " AND status = ?"
                params.append(status_filter)
                
            if market_filter and market_filter != "ALL":
                query += " AND market = ?"
                params.append(market_filter)
                
            query += " ORDER BY created_at DESC"
            cursor.execute(query, params)
            rows = cursor.fetchall()

            results = []
            for r in rows:
                item = dict(r)
                if item.get("jev_evaluation"):
                    try:
                        item["jev_evaluation"] = json.loads(item["jev_evaluation"])
                    except Exception:
                        pass
                results.append(item)
            return results

    def get_job_by_id(self, job_id: str) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM job_applications WHERE id = ?", (job_id,))
            row = cursor.fetchone()
            if not row:
                return None
            item = dict(row)
            if item.get("jev_evaluation"):
                try:
                    item["jev_evaluation"] = json.loads(item["jev_evaluation"])
                except Exception:
                    pass
            return item

    def update_status(self, job_id: str, new_status: str, notes: Optional[str] = None):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            now_str = datetime.datetime.now().strftime("%Y-%m-%d")
            
            if new_status == "APPLIED":
                # Automatically calculate follow-up due date (7 days from application)
                follow_up_due = (datetime.datetime.now() + datetime.timedelta(days=7)).strftime("%Y-%m-%d")
                cursor.execute("""
                    UPDATE job_applications
                    SET status = ?, applied_date = ?, follow_up_due_date = ?, notes = COALESCE(?, notes)
                    WHERE id = ?
                """, (new_status, now_str, follow_up_due, notes, job_id))
            else:
                cursor.execute("""
                    UPDATE job_applications
                    SET status = ?, notes = COALESCE(?, notes)
                    WHERE id = ?
                """, (new_status, notes, job_id))
            conn.commit()

    def generate_followup_email(self, job_id: str, follow_up_stage: int = 1) -> Dict[str, str]:
        """
        Drafts a high-impact follow up email for Vinayak to send to the recruiter / hiring manager.
        """
        job = self.get_job_by_id(job_id)
        if not job:
            return {"subject": "Job not found", "body": ""}

        recipient = job.get("contact_person", "Hiring Manager")
        company = job.get("company", "the company")
        title = job.get("title", "Operations Role")
        applied_date = job.get("applied_date", "earlier this month")

        first_name = recipient.split()[0] if recipient else "Hiring Manager"

        if follow_up_stage == 1:
            subject = f"Following up: Application for {title} – Vinayak Gangan"
            body = (
                f"Dear {first_name},\n\n"
                f"I hope this note finds you well.\n\n"
                f"I am following up on my application submitted on {applied_date} for the {title} position at {company}.\n\n"
                f"As an Operations Manager currently overseeing 2,000 MT/month chemical and polymer manufacturing operations "
                f"at Purechem Manufacturing, I remain very enthusiastic about how my operational track record—including "
                f"reducing batch cycle times from 36h to 28h and managing high-standard IATF/ISO audits—can support {company}'s growth.\n\n"
                f"I would appreciate the opportunity to confirm whether my profile and credentials have been reviewed, and "
                f"whether you require any further documentation regarding my background or permit eligibility.\n\n"
                f"Thank you again for your time and guidance.\n\n"
                f"Kind regards,\n\n"
                f"Vinayak Gangan\n"
                f"Operations Manager\n"
                f"vinayak.gangan14@gmail.com\n"
                f"LinkedIn / Relocation Ready"
            )
        else: # Stage 2 (Day 14)
            subject = f"Checking in / Update: {title} – Vinayak Gangan"
            body = (
                f"Dear {first_name},\n\n"
                f"I hope you are having a productive week.\n\n"
                f"I wanted to briefly reconnect regarding the {title} opening at {company}. Given my background leading large-scale "
                f"manufacturing plants (70+ workforce, adhesives and polymers) and postgraduate qualifications in Data Science from UT Austin, "
                f"I am eager to learn if {company} is progressing to candidate interviews for this vacancy.\n\n"
                f"If you are available for a brief 10-minute call this week, I would welcome the chance to speak.\n\n"
                f"Sincerely,\n\n"
                f"Vinayak Gangan\n"
                f"vinayak.gangan14@gmail.com"
            )

        return {"subject": subject, "body": body}

    def get_pipeline_summary(self) -> Dict[str, Any]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT status, COUNT(*) FROM job_applications GROUP BY status")
            status_counts = dict(cursor.fetchall())
            
            cursor.execute("SELECT market, COUNT(*) FROM job_applications GROUP BY market")
            market_counts = dict(cursor.fetchall())

            cursor.execute("SELECT COUNT(*) FROM job_applications")
            total = cursor.fetchone()[0]

            return {
                "total_jobs": total,
                "status_breakdown": status_counts,
                "market_breakdown": market_counts
            }
