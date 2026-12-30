"""
Application CRM & Lifecycle Tracker for Vinayak Gangan.
Persists evaluated jobs, application statuses, tailored document links,
and generates automated follow-up communications.
"""

from contextlib import closing, contextmanager
import sqlite3
import json
import datetime
from typing import List, Dict, Any, Optional

class PostgresCursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, params=()):
        self.cursor.execute(query.replace("?", "%s"), params)

    def __getattr__(self, name):
        return getattr(self.cursor, name)


class CRMTracker:
    def __init__(self, db_path: str = "data/jobs.db", database_url: Optional[str] = None):
        self.db_path = db_path
        self.database_url = database_url
        self._init_db()
        if database_url:
            self._seed_database()

    @contextmanager
    def _cursor(self, write=False):
        if self.database_url:
            import psycopg

            # Keep one set of SQL statements for SQLite and PostgreSQL.
            with psycopg.connect(self.database_url, autocommit=not write, connect_timeout=8, prepare_threshold=None) as conn:
                with conn.cursor() as cursor:
                    yield PostgresCursor(cursor)
        else:
            with closing(sqlite3.connect(self.db_path)) as conn, conn:
                if write:
                    conn.execute("BEGIN IMMEDIATE")
                yield conn.cursor()

    def _seed_database(self):
        with self._cursor(write=True) as cursor:
            cursor.execute("LOCK TABLE job_applications IN SHARE ROW EXCLUSIVE MODE")
            cursor.execute("SELECT 1 FROM job_applications LIMIT 1")
            if cursor.fetchone():
                return
            with closing(sqlite3.connect(self.db_path)) as seed:
                rows = seed.execute("""
                    SELECT id, title, company, location, market, salary, contact_person,
                           contact_email, source, url, description, jev_evaluation, status,
                           applied_date, follow_up_due_date, notes, created_at
                    FROM job_applications
                """)
                for row in rows:
                    cursor.execute("""
                        INSERT INTO job_applications (
                            id, title, company, location, market, salary, contact_person,
                            contact_email, source, url, description, jev_evaluation, status,
                            applied_date, follow_up_due_date, notes, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (*row[:-1], datetime.datetime.fromisoformat(row[-1]) if row[-1] else None))


    def _init_db(self):
        with self._cursor(write=True) as cursor:
            if self.database_url:
                cursor.execute("SELECT pg_advisory_xact_lock(73194201)")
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
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS application_outbox (
                    entry TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def get_outbox_logs(self):
        with self._cursor() as cursor:
            cursor.execute("SELECT entry FROM application_outbox ORDER BY created_at DESC LIMIT 100")
            return [json.loads(row[0]) for row in cursor.fetchall()]

    def log_application_failure(self, entry):
        with self._cursor(write=True) as cursor:
            cursor.execute("INSERT INTO application_outbox (entry) VALUES (?)", (json.dumps(entry),))

    def upsert_job(self, job: Dict[str, Any], jev_eval: Optional[Dict[str, Any]] = None, status: Optional[str] = None):
        self.upsert_jobs([(job, jev_eval)], status=status)

    def upsert_jobs(self, jobs, status: Optional[str] = None):
        with self._cursor(write=True) as cursor:
            if self.database_url:
                cursor.execute("SELECT pg_advisory_xact_lock(73194202)")
            for job, evaluation in jobs:
                self._upsert_job(cursor, job, evaluation, status)

    def _upsert_job(self, cursor, job, jev_eval, status):
        title_norm = job.get("title", "").strip().lower()
        company_norm = job.get("company", "").strip().lower()
        url_norm = job.get("url", "").strip()
        location_norm = job.get("location", "").strip().lower()

        # Check if job exists by ID, by (title + company + location), or by URL
        cursor.execute("""
            SELECT id, status, jev_evaluation FROM job_applications
            WHERE id = ?
               OR (LOWER(TRIM(title)) = ? AND LOWER(TRIM(company)) = ? AND LOWER(TRIM(location)) = ?)
               OR (url = ? AND url <> '')
            ORDER BY CASE WHEN id = ? THEN 0 ELSE 1 END, id
        """, (job["id"], title_norm, company_norm, location_norm, url_norm, job["id"]))
        row = cursor.fetchone()

        if row:
            actual_id = row[0]
            prev_status = row[1]
            # Preserve APPLIED / INTERVIEW / OFFER / TAILORED statuses so candidate never loses work
            if prev_status in ["APPLIED", "INTERVIEW_SCHEDULED", "OFFER_RECEIVED", "TAILORED"]:
                new_status = prev_status
            elif status:
                new_status = status
            elif jev_eval:
                dec = jev_eval.get("decision", "")
                if dec.startswith("APPLY") or "AUTOPILOT" in dec:
                    new_status = "JEV_QUALIFIED"
                elif dec.startswith("REJECT"):
                    new_status = "FILTERED_OUT"
                else:
                    new_status = "DISCOVERED"
            else:
                new_status = prev_status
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
                status = CASE
                    WHEN job_applications.status IN ('APPLIED', 'INTERVIEW_SCHEDULED', 'OFFER_RECEIVED')
                    THEN job_applications.status
                    ELSE excluded.status
                END
        """, (
            actual_id, job.get("title", ""), job.get("company", ""),
            job.get("location", ""), job.get("market", "UNKNOWN"), job.get("salary", ""),
            job.get("contact_person", ""), job.get("contact_email", ""),
            job.get("source", ""), job.get("url", ""), job.get("description", ""),
            jev_json, new_status
        ))

    def get_all_jobs(self, status_filter: Optional[str] = None, market_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._cursor() as cursor:
            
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
                item = dict(zip((column[0] for column in cursor.description), r))
                if item.get("jev_evaluation"):
                    try:
                        item["jev_evaluation"] = json.loads(item["jev_evaluation"])
                    except Exception:
                        pass
                results.append(item)
            return results

    def get_job_by_id(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self._cursor() as cursor:
            cursor.execute("SELECT * FROM job_applications WHERE id = ?", (job_id,))
            row = cursor.fetchone()
            if not row:
                return None
            item = dict(zip((column[0] for column in cursor.description), row))
            if item.get("jev_evaluation"):
                try:
                    item["jev_evaluation"] = json.loads(item["jev_evaluation"])
                except Exception:
                    pass
            return item

    def update_status(self, job_id: str, new_status: str, notes: Optional[str] = None, *, sent_entry=None):
        with self._cursor(write=True) as cursor:
            now_str = datetime.datetime.now().strftime("%Y-%m-%d")
            
            if new_status == "APPLIED":
                # Automatically calculate follow-up due date (7 days from application)
                follow_up_due = (datetime.datetime.now() + datetime.timedelta(days=7)).strftime("%Y-%m-%d")
                cursor.execute("""
                    UPDATE job_applications
                    SET status = ?, applied_date = COALESCE(applied_date, ?),
                        follow_up_due_date = COALESCE(follow_up_due_date, ?), notes = COALESCE(?, notes)
                    WHERE id = ?
                """, (new_status, now_str, follow_up_due, notes, job_id))
            else:
                cursor.execute("""
                    UPDATE job_applications
                    SET status = ?, notes = COALESCE(?, notes)
                    WHERE id = ?
                """, (new_status, notes, job_id))


            updated = cursor.rowcount > 0
            if updated and sent_entry:
                cursor.execute("INSERT INTO application_outbox (entry) VALUES (?)", (json.dumps(sent_entry),))
            return updated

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
                f"As an Operations Manager currently overseeing six manufacturing units and approximately 450 employees "
                f"at Purechem Manufacturing, I remain very enthusiastic about how my operational track record—including "
                f"reducing batch cycle times from 36h to 28h and supporting IATF and ISO audits—can support {company}'s growth.\n\n"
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
                f"six manufacturing units with approximately 450 employees and postgraduate qualifications in Data Science from UT Austin, "
                f"I am eager to learn if {company} is progressing to candidate interviews for this vacancy.\n\n"
                f"If you are available for a brief 10-minute call this week, I would welcome the chance to speak.\n\n"
                f"Sincerely,\n\n"
                f"Vinayak Gangan\n"
                f"vinayak.gangan14@gmail.com"
            )

        return {"subject": subject, "body": body}

    def get_pipeline_summary(self) -> Dict[str, Any]:
        with self._cursor() as cursor:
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

    def prune_irrelevant_jobs(self, keep_fn) -> int:
        """
        Safely removes old unapplied scraped jobs (JOB-LINKEDIN-*) that fail the
        preferred-industry or contact-email gate. Never removes APPLIED, TAILORED,
        INTERVIEW_SCHEDULED, OFFER_RECEIVED, seed, or custom jobs.
        """
        protected = {"APPLIED", "INTERVIEW_SCHEDULED", "OFFER_RECEIVED", "TAILORED"}
        removed = 0
        with self._cursor(write=True) as cursor:
            cursor.execute(
                "SELECT id, title, company, contact_email, description, status, applied_date "
                "FROM job_applications WHERE id LIKE ?",
                ("JOB-LINKEDIN-%",),
            )
            rows = cursor.fetchall()
            to_delete = []
            for row in rows:
                job_id, title, company, contact_email, description, status, applied_date = row
                if applied_date or (status in protected):
                    continue
                if not keep_fn({
                    "id": job_id,
                    "title": title or "",
                    "company": company or "",
                    "contact_email": contact_email or "",
                    "description": description or "",
                }):
                    to_delete.append(job_id)
            if to_delete:
                placeholders = ",".join("?" for _ in to_delete)
                cursor.execute(f"DELETE FROM job_applications WHERE id IN ({placeholders})", tuple(to_delete))
                removed = len(to_delete)
        return removed
