"""
Autonomous Gmail SMTP Email Dispatcher for Vinayak Gangan.
Sends tailored application emails with professional Times New Roman formatting,
zero markdown asterisks (**), and ATTACHES BOTH genuine PDF documents:
1. Vinayak_Gangan_Cover_Letter.pdf
2. Vinayak_Gangan_Resume.pdf
"""

import os
import re
import json
import smtplib
import ssl
import datetime
import unicodedata
from email.header import Header
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import Dict, Any, Optional, Tuple

CONFIG_FILE = "data/email_config.json"
OUTBOX_LOG_FILE = "data/outbox_log.json"

class GmailDispatcher:
    def __init__(self, config_path: str = CONFIG_FILE, *, log_to_file: bool = True):
        self.config_path = config_path
        self.log_to_file = log_to_file
        self._ensure_config()

    def _ensure_config(self):
        if not os.path.exists(self.config_path):
            default_cfg = {
                "sender_email": "vinayak.gangan14@gmail.com",
                "app_password": "",
                "sender_name": "Vinayak Gangan",
                "daily_send_limit": 15,
                "auto_send_enabled": False,
                "min_jev_score_for_auto_send": 70.0
            }
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(default_cfg, f, indent=2)

    def get_config(self) -> Dict[str, Any]:
        cfg = self._get_raw_config()
        masked = cfg.copy()
        if masked.get("app_password"):
            masked["app_password_masked"] = "••••••••••••" + masked["app_password"][-4:]
            masked["is_configured"] = True
        else:
            masked["app_password_masked"] = ""
            masked["is_configured"] = False
        return masked

    def save_config(self, new_cfg: Dict[str, Any]) -> Dict[str, Any]:
        cfg = self._get_raw_config()
        if "sender_email" in new_cfg:
            cfg["sender_email"] = new_cfg["sender_email"].strip()
        if "app_password" in new_cfg and new_cfg["app_password"].strip():
            cfg["app_password"] = new_cfg["app_password"].replace(" ", "").strip()
        if "auto_send_enabled" in new_cfg:
            cfg["auto_send_enabled"] = bool(new_cfg["auto_send_enabled"])
        if "daily_send_limit" in new_cfg:
            cfg["daily_send_limit"] = int(new_cfg["daily_send_limit"])
        if "min_jev_score_for_auto_send" in new_cfg:
            cfg["min_jev_score_for_auto_send"] = float(new_cfg["min_jev_score_for_auto_send"])

        cfg.pop("app_password_masked", None)
        cfg.pop("is_configured", None)

        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(cfg, f, indent=2)
        except OSError:
            # Fallback to /tmp if root is read-only (e.g. Vercel)
            fallback_path = "/tmp/email_config.json"
            self.config_path = fallback_path
            with open(fallback_path, "w", encoding="utf-8") as f:
                json.dump(cfg, f, indent=2)

        return self.get_config()

    def format_email_bodies(self, md_text: str) -> Tuple[str, str]:
        """
        Transforms raw Markdown into:
        1. Clean plain text (all ** asterisks and # stripped).
        2. Elegant HTML body in Times New Roman typography with <strong> tags.
        """
        lines = md_text.strip().split("\n")
        
        # 1. Clean plain text
        clean_lines = []
        for line in lines:
            if line.startswith("# "):
                clean_lines.append(line.replace("# ", "").strip())
            elif line.startswith("## "):
                clean_lines.append(line.replace("## ", "").strip())
            elif line.strip() == "---":
                continue
            else:
                # Strip all ** bold asterisks
                l = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
                if l.strip().startswith("* "):
                    l = "  • " + l.strip()[2:]
                clean_lines.append(l)

        plain_text = "\n".join(clean_lines).strip()
        plain_text += "\n\n---\nAttached Documents (PDF):\n1. Vinayak_Gangan_Cover_Letter.pdf\n2. Vinayak_Gangan_Resume.pdf\n"

        # 2. Rich HTML in Times New Roman
        html_paragraphs = []
        in_list = False

        for line in lines:
            s = line.strip()
            if not s:
                if in_list:
                    html_paragraphs.append("</ul>")
                    in_list = False
                continue
            if s.startswith("# ") or s.startswith("## ") or s == "---":
                continue

            # Convert **text** to <strong>text</strong>
            formatted = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", s)

            if s.startswith("* "):
                if not in_list:
                    html_paragraphs.append("<ul style=\"margin: 8px 0 14px 22px; padding: 0;\">")
                    in_list = True
                item_text = formatted[2:].strip()
                html_paragraphs.append(f"<li style=\"margin-bottom: 6px; line-height: 1.5;\">{item_text}</li>")
            else:
                if in_list:
                    html_paragraphs.append("</ul>")
                    in_list = False
                html_paragraphs.append(f"<p style=\"margin-bottom: 12px; line-height: 1.6;\">{formatted}</p>")

        if in_list:
            html_paragraphs.append("</ul>")

        body_inner = "\n".join(html_paragraphs)

        html_body = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{
    font-family: 'Times New Roman', Times, Georgia, serif;
    font-size: 15px;
    line-height: 1.6;
    color: #111827;
    background-color: #ffffff;
    margin: 0;
    padding: 10px 0;
  }}
  p {{ margin-bottom: 12px; line-height: 1.6; }}
  ul {{ margin: 8px 0 14px 22px; padding: 0; }}
  li {{ margin-bottom: 6px; line-height: 1.5; }}
  strong {{ font-weight: bold; color: #0f172a; }}
  .header-block {{ border-bottom: 2px solid #1e3a8a; padding-bottom: 8px; margin-bottom: 16px; }}
  .name {{ font-size: 20px; font-weight: bold; color: #1e3a8a; letter-spacing: 0.5px; }}
  .contact {{ font-size: 13px; color: #475569; margin-top: 3px; }}
  .attachment-box {{
    margin-top: 22px;
    padding: 12px 16px;
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #1e3a8a;
    border-radius: 4px;
    font-size: 13.5px;
    color: #334155;
    line-height: 1.5;
  }}
</style>
</head>
<body>
  <div class="header-block">
    <div class="name">VINAYAK GANGAN</div>
    <div class="contact">
      Email: vinayak.gangan14@gmail.com &bull; Call & WhatsApp: <strong>+234 904 511 4418</strong> (NG) | <strong>+91 91677 92646</strong> (IN) &bull; Nigeria (Open to Relocation)
    </div>
  </div>
  {body_inner}
  <div class="signature-box" style="margin-top: 22px; padding-top: 14px; border-top: 1px solid #cbd5e1; font-family: 'Times New Roman', Times, Georgia, serif;">
    <div style="font-size: 16px; font-weight: bold; color: #1e3a8a;">Vinayak Gangan</div>
    <div style="font-size: 13.5px; color: #334155; margin-top: 2px;">Operations Manager | Chemical & Polymer Manufacturing</div>
    <div style="font-size: 13px; color: #475569; margin-top: 5px; line-height: 1.5;">
      <strong>Call & WhatsApp:</strong> <a href="tel:+2349045114418" style="color: #1e3a8a; text-decoration: none;">+234 904 511 4418</a> (Nigeria) &bull; <a href="https://wa.me/919167792646" style="color: #059669; text-decoration: none; font-weight: bold;">+91 91677 92646</a> (India / WhatsApp)<br>
      <strong>Email:</strong> <a href="mailto:vinayak.gangan14@gmail.com" style="color: #1e3a8a;">vinayak.gangan14@gmail.com</a> &bull; <strong>Location:</strong> Nigeria (Open to Relocation)
    </div>
  </div>
  <div class="attachment-box">
    <strong>Attached Documents (PDF):</strong><br>
    &bull; Vinayak_Gangan_Cover_Letter.pdf<br>
    &bull; Vinayak_Gangan_Resume.pdf
  </div>
</body>
</html>"""

        return plain_text, html_body

    def test_connection(self, recipient_override: Optional[str] = None) -> Dict[str, Any]:
        raw_cfg = self._get_raw_config()
        sender_email = raw_cfg.get("sender_email")
        app_password = raw_cfg.get("app_password")

        if not app_password:
            return {
                "success": False,
                "error": "Google App Password is missing. Please generate a 16-character App Password from your Google Account."
            }

        target = recipient_override or sender_email
        subject = "JEV Job Hunter: Gmail Connection Verified Successfully"
        
        sample_letter = (
            "Dear Vinayak,\n\n"
            "This is an automated confirmation that your Gmail is successfully linked to the JEV Global Job Hunter.\n\n"
            "Your application emails will now be sent with Times New Roman typography, zero asterisks, "
            "and your contact numbers (+234 904 511 4418 and +91 91677 92646 / WhatsApp) prominently featured in every header and signature.\n\n"
            "Best regards,\nVinayak Gangan\n"
            "Direct Call & WhatsApp: +234 904 511 4418 (Nigeria) | +91 91677 92646 (India)\n"
            "Email: vinayak.gangan14@gmail.com"
        )
        plain_body, html_body = self.format_email_bodies(sample_letter)

        msg = MIMEMultipart("mixed")
        msg["Subject"] = str(Header(subject, "utf-8"))
        msg["From"] = f"Vinayak Gangan <{sender_email}>"
        msg["To"] = target

        body_cont = MIMEMultipart("alternative")
        body_cont.attach(MIMEText(plain_body, "plain", "utf-8"))
        body_cont.attach(MIMEText(html_body, "html", "utf-8"))
        msg.attach(body_cont)

        try:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
                server.login(sender_email, app_password)
                server.sendmail(sender_email, target, msg.as_bytes())
            
            self._log_outbox({
                "job_id": "TEST_CONN",
                "recipient": target,
                "subject": subject,
                "status": "SENT_TEST",
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            return {"success": True, "message": f"Test email sent successfully to {target}."}
        except Exception as e:
            return {"success": False, "error": f"SMTP Error: {str(e)}"}

    def send_application(
        self,
        job: Dict[str, Any],
        cover_letter_text: str,
        cover_letter_pdf_path: Optional[str] = None,
        resume_pdf_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Dispatches email with Times New Roman typography, zero asterisks, and attached PDFs."""
        raw_cfg = self._get_raw_config()
        sender_email = raw_cfg.get("sender_email")
        app_password = raw_cfg.get("app_password")

        if not app_password:
            return {
                "success": False,
                "error": "Google App Password not configured. Email was not sent."
            }

        recipient_email = (job.get("contact_email") or "").strip()
        # Normalize accented characters (e.g. ú, é, ü) to ASCII for SMTP RCPT TO compatibility
        recipient_email = unicodedata.normalize("NFKD", recipient_email).encode("ascii", "ignore").decode("ascii")
        if not recipient_email or "@" not in recipient_email:
            return {
                "success": False,
                "error": f"Invalid or missing contact email for job {job.get('id')}"
            }

        job_title = job.get("title", "Operations Leadership Role")
        company = job.get("company", "Company")
        subject = f"Application: {job_title} - Vinayak Gangan"

        # Format bodies: clean plain text (no asterisks) + rich Times New Roman HTML
        plain_body, html_body = self.format_email_bodies(cover_letter_text)

        msg = MIMEMultipart("mixed")
        msg["Subject"] = str(Header(subject, "utf-8"))
        msg["From"] = f"Vinayak Gangan <{sender_email}>"
        msg["To"] = recipient_email
        msg["Reply-To"] = sender_email

        body_cont = MIMEMultipart("alternative")
        body_cont.attach(MIMEText(plain_body, "plain", "utf-8"))
        body_cont.attach(MIMEText(html_body, "html", "utf-8"))
        msg.attach(body_cont)

        attached_files = []

        # 1. Attach Cover Letter PDF
        if cover_letter_pdf_path and os.path.exists(cover_letter_pdf_path):
            try:
                with open(cover_letter_pdf_path, "rb") as f_cl:
                    attach_cl = MIMEApplication(f_cl.read(), _subtype="pdf")
                    attach_cl.add_header("Content-Disposition", "attachment", filename="Vinayak_Gangan_Cover_Letter.pdf")
                    msg.attach(attach_cl)
                    attached_files.append("Vinayak_Gangan_Cover_Letter.pdf")
            except Exception as ex:
                print(f"Error attaching Cover Letter PDF: {ex}")

        # 2. Attach Resume PDF
        if resume_pdf_path and os.path.exists(resume_pdf_path):
            try:
                with open(resume_pdf_path, "rb") as f_cv:
                    attach_cv = MIMEApplication(f_cv.read(), _subtype="pdf")
                    attach_cv.add_header("Content-Disposition", "attachment", filename="Vinayak_Gangan_Resume.pdf")
                    msg.attach(attach_cv)
                    attached_files.append("Vinayak_Gangan_Resume.pdf")
            except Exception as ex:
                print(f"Error attaching Resume PDF: {ex}")

        try:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
                server.login(sender_email, app_password)
                server.sendmail(sender_email, recipient_email, msg.as_bytes())

            log_entry = {
                "job_id": job.get("id"),
                "job_title": job_title,
                "company": company,
                "recipient": recipient_email,
                "subject": subject,
                "attachments": attached_files,
                "status": f"SENT_AUTONOMOUS ({len(attached_files)} PDFs)",
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            if self.log_to_file:
                self._log_outbox(log_entry)
            return {"success": True, "log": log_entry}
        except Exception as e:
            err_entry = {
                "job_id": job.get("id"),
                "recipient": recipient_email,
                "status": f"FAILED: {str(e)}",
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            if self.log_to_file:
                self._log_outbox(err_entry)
            return {"success": False, "error": str(e), "log": err_entry}

    def _get_outbox_path(self) -> str:
        if os.environ.get("VERCEL") == "1":
            return "/tmp/outbox_log.json"
        return OUTBOX_LOG_FILE

    def get_outbox_logs(self) -> list:
        log_file = self._get_outbox_path()
        if not os.path.exists(log_file):
            return []
        try:
            with open(log_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _log_outbox(self, entry: Dict[str, Any]):
        log_file = self._get_outbox_path()
        logs = self.get_outbox_logs()
        logs.insert(0, entry)
        try:
            os.makedirs(os.path.dirname(log_file), exist_ok=True)
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(logs[:100], f, indent=2)
        except Exception as e:
            print(f"Error logging to outbox: {e}")

    def _get_raw_config(self) -> Dict[str, Any]:
        cfg = {}
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
            except Exception:
                cfg = {}

        # Environment variable overrides (ideal for Vercel secrets)
        if os.environ.get("GMAIL_APP_PASSWORD"):
            cfg["app_password"] = os.environ.get("GMAIL_APP_PASSWORD").replace(" ", "").strip()
        elif os.environ.get("APP_PASSWORD"):
            cfg["app_password"] = os.environ.get("APP_PASSWORD").replace(" ", "").strip()

        if os.environ.get("GMAIL_SENDER"):
            cfg["sender_email"] = os.environ.get("GMAIL_SENDER").strip()
        elif os.environ.get("SENDER_EMAIL"):
            cfg["sender_email"] = os.environ.get("SENDER_EMAIL").strip()
        elif "sender_email" not in cfg:
            cfg["sender_email"] = "vinayak.gangan14@gmail.com"

        if os.environ.get("PHONE_NIGERIA"):
            cfg["phone_nigeria"] = os.environ.get("PHONE_NIGERIA").strip()
        if os.environ.get("PHONE_INDIA"):
            cfg["phone_india"] = os.environ.get("PHONE_INDIA").strip()
        if os.environ.get("WHATSAPP"):
            cfg["whatsapp"] = os.environ.get("WHATSAPP").strip()

        if "sender_name" not in cfg:
            cfg["sender_name"] = "Vinayak Gangan"
        if "daily_send_limit" not in cfg:
            cfg["daily_send_limit"] = 15
        if "auto_send_enabled" not in cfg:
            cfg["auto_send_enabled"] = False
        if "min_jev_score_for_auto_send" not in cfg:
            cfg["min_jev_score_for_auto_send"] = 70.0

        return cfg
