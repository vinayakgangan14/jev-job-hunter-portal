"""
ATS-Compliant Tailored CV & Cover Letter Engine for Vinayak Gangan.
Generates dynamically tailored Markdown, HTML, and genuine PDF documents
(both Cover Letter and Resume) for each target job opportunity.
"""

import os
from html import escape
import json
import datetime
from typing import Dict, Any
from xhtml2pdf import pisa

class DocumentGenerator:
    def __init__(self, output_dir: str = "data/generated_docs"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.name = "VINAYAK GANGAN"
        self.email = "vinayak.gangan14@gmail.com"
        self.phone_ng = "+234 904 511 4418"
        self.phone_in = "+91 91677 92646"
        self.whatsapp = "+91 91677 92646 / +234 904 511 4418"
        self.location = "Nigeria"
        self.citizenship = "Indian"
        self.degree_1 = "Postgraduate Program in Data Science and Business Analytics - The University of Texas at Austin"
        self.degree_2 = "Bachelor of Engineering in Chemical Engineering"

    def generate_cover_letter(self, job: Dict[str, Any], jev_eval: Dict[str, Any]) -> Dict[str, str]:
        recipient = job.get("contact_person", "Hiring Team")
        company = job.get("company", "the Organization")
        job_title = job.get("title", "Operations Leadership Role")
        location = job.get("location", "the designated location")
        market = jev_eval.get("target_market", "WESTERN")
        today_str = datetime.datetime.now().strftime("%d %B %Y")

        if market == "WESTERN":
            visa_clause = (
                f"I am currently based in Nigeria and would require employer support for the relevant employment permit "
                f"(such as the Irish Critical Skills Employment Permit or local skilled worker sponsorship). "
                f"I would welcome a confidential discussion to understand {company}'s requirements and how my proven manufacturing leadership "
                f"can be effectively deployed."
            )
        elif market == "INDIA":
            visa_clause = (
                f"As an Indian national managing high-throughput operations internationally, I am strategically exploring executive "
                f"leadership roles in India with leading chemical and specialty manufacturers. Given {company}'s manufacturing footprint, "
                f"I am prepared to immediately drive operational transformation and scale."
            )
        elif market == "EAST_AFRICA":
            visa_clause = (
                f"Having successfully driven operations leadership within Sub-Saharan manufacturing environments, I am particularly interested "
                f"in manufacturing leadership opportunities in East Africa, with Kenya and Tanzania as my relocation priorities. "
                f"My work in Nigeria includes coordinating statutory inspections and environmental and workplace compliance."
            )
        else: # ASIA
            visa_clause = (
                f"I am currently based in Nigeria and open to relocation to {location}. I am eager to discuss the expatriate or Employment Pass "
                f"framework and demonstrate how my chemical manufacturing background aligns with {company}'s regional standards."
            )

        markdown_content = f"""# {self.name}
**Email:** {self.email} | **Phone / WhatsApp:** {self.phone_ng} (NG) / {self.phone_in} (IN) | **Location:** {self.location} (Open to Relocation)

---

**Date:** {today_str}  
**To:** {recipient}  
**Company:** {company}  
**Location:** {location}  

**Subject: Application for {job_title}**

Dear {recipient.split()[0] if recipient else 'Hiring Manager'},

I am writing to express my strong interest in the **{job_title}** opportunity at **{company}** in **{location}**. I am currently an Operations Manager with **Purechem Manufacturing Nigeria Ltd.**, having successfully progressed from Production Manager, and bring comprehensive manufacturing leadership experience across chemical, polymer, and industrial adhesives operations.

In my current role, I oversee operations across **six manufacturing units and approximately 450 employees**. I coordinate production, inventory, maintenance, utilities, quality and procurement, using ERP reports to review costs and follow up on operational exceptions.

My professional trajectory has consistently delivered measurable operational improvements:
* **Batch Cycle Time Optimization:** At Purechem, I spearheaded engineering adjustments that reduced batch cycle time from **36 hours down to 28 hours** (22% reduction).
* **Plant Expansion:** At Purechem, I secured approval for approximately **USD 150,000 in CAPEX** and currently lead a greenfield polyester and polyurethane resins project.
* **Yield & Material Efficiency:** During my earlier tenure at **Macro Polymers**, I engineered process refinements that improved batch yield by **200 kg on an 8 MT production batch**.
* **Audits & Regulatory Clearances:** I supported successful **IATF 16949 and ISO audits** and factory environmental clearance, as well as customer audits involving **Tata Motors, Mahindra & Mahindra, and Mercedes-Benz**.

My foundation combines frontline plant and production leadership with robust technical expertise. I have managed end-to-end product development, formulation scale-up, and chemical manufacturing across adhesives, resins, polymers, and construction chemicals. In addition, I hold a **Bachelor of Engineering in Chemical Engineering** and completed postgraduate education in **Data Science and Business Analytics from The University of Texas at Austin**, complementing my experience with ERP-based performance reporting and exception analysis.

{visa_clause}

Thank you for your time, consideration, and review of my credentials. I would be pleased to provide any further information and discuss how my operational leadership can contribute to {company}'s production and efficiency objectives.

Yours sincerely,  
**{self.name}**  
Email: {self.email}  
Direct Phone & WhatsApp: {self.phone_ng} (Nigeria) | {self.phone_in} (India)  
Location: Nigeria | Open to Relocation
"""

        # HTML optimized for both Web Preview and PDF conversion
        html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Cover Letter - {self.name} - {company}</title>
<style>
  @page {{ size: a4 portrait; margin: 2cm 1.8cm; }}
  body {{ font-family: Helvetica, Arial, sans-serif; line-height: 1.5; color: #1e293b; font-size: 10pt; }}
  .header {{ text-align: center; border-bottom: 2px solid #1e3a8a; padding-bottom: 12px; margin-bottom: 20px; }}
  .name {{ font-size: 20pt; font-weight: bold; color: #1e3a8a; letter-spacing: 0.5px; margin-bottom: 3px; }}
  .contact {{ font-size: 9pt; color: #475569; }}
  .meta-block {{ margin-bottom: 16px; font-size: 9.5pt; color: #334155; line-height: 1.4; }}
  .re-line {{ font-weight: bold; color: #0f172a; margin: 14px 0; font-size: 10.5pt; }}
  p {{ margin-bottom: 10px; font-size: 9.5pt; text-align: justify; line-height: 1.5; }}
  ul {{ margin: 6px 0 12px 18px; padding: 0; }}
  li {{ margin-bottom: 4px; font-size: 9.5pt; }}
  .signoff {{ margin-top: 20px; font-size: 9.5pt; }}
</style>
</head>
<body>
  <div class="header">
    <div class="name">{self.name}</div>
    <div class="contact">Email: {self.email} &bull; Call & WhatsApp: {self.phone_ng} (NG) / {self.phone_in} (IN) &bull; {self.location} (Open to Relocation)</div>
  </div>

  <div class="meta-block">
    <strong>Date:</strong> {today_str}<br>
    <strong>To:</strong> {recipient}<br>
    <strong>Company:</strong> {company}<br>
    <strong>Location:</strong> {location}
  </div>

  <div class="re-line">Re: Application for {job_title}</div>

  <p>Dear {recipient.split()[0] if recipient else 'Hiring Manager'},</p>

  <p>I am writing to express my interest in the <strong>{job_title}</strong> opportunity at <strong>{company}</strong> in <strong>{location}</strong>. I am currently an Operations Manager with <strong>Purechem Manufacturing Nigeria Ltd.</strong>, having progressed from Production Manager, and bring comprehensive manufacturing leadership experience across chemical, polymer, and industrial adhesives operations.</p>

  <p>In my current role, I oversee operations across <strong>six manufacturing units and approximately 450 employees</strong>. I coordinate production, inventory, maintenance, utilities, quality and procurement, using ERP reports to review costs and follow up on operational exceptions.</p>

  <p>My background includes verified, measurable operational improvements:</p>
  <ul>
    <li><strong>Cycle Time Reduction:</strong> At Purechem, I reduced batch cycle time from <strong>36 hours to 28 hours</strong> (22% reduction).</li>
    <li><strong>Plant Expansion:</strong> At Purechem, I secured approval for approximately <strong>USD 150,000 in CAPEX</strong> and currently lead a greenfield polyester and polyurethane resins project.</li>
    <li><strong>Yield Enhancement:</strong> During my earlier role at <strong>Macro Polymers</strong>, I improved batch yield by <strong>200 kg on an 8 MT batch</strong>.</li>
    <li><strong>Audits & Standards:</strong> Supported successful <strong>IATF and ISO audits</strong> and factory environmental clearance, as well as customer audits involving <strong>Tata, Mahindra, and Mercedes-Benz</strong>.</li>
  </ul>

  <p>My background combines practical plant and production management with technical expertise in chemical manufacturing. I have worked across adhesives, polymers, specialty chemicals, and construction chemical products, supporting formulation scale-up and lean manufacturing. I also hold qualifications in <strong>Chemical Engineering</strong> and postgraduate education in <strong>Data Science and Business Analytics from The University of Texas at Austin</strong>.</p>

  <p>{visa_clause}</p>

  <p>Thank you for your time and consideration. I would be pleased to provide any further information and discuss how my experience could contribute to {company}'s operational objectives.</p>

  <div class="signoff">
    Yours sincerely,<br><br>
    <strong>{self.name}</strong><br>
    <div style="color:#475569; font-size:9pt; margin-top:4px; line-height:1.5;">
      <strong>Email:</strong> {self.email}<br>
      <strong>Direct Phone & WhatsApp:</strong> {self.phone_ng} (Nigeria) &bull; {self.phone_in} (India)<br>
      <strong>Location:</strong> Nigeria | Open to Relocation
    </div>
  </div>
</body>
</html>
"""
        return {"markdown": markdown_content, "html": html_content}

    def generate_tailored_resume(self, job: Dict[str, Any], jev_eval: Dict[str, Any]) -> Dict[str, str]:
        summary = (
            "Manufacturing and operations leader overseeing six manufacturing units and approximately "
            "450 employees. Integrates production, stores, maintenance, utilities, quality, procurement, "
            "cost control and statutory compliance through ERP reporting and departmental reviews."
        )
        sections = [
            ("Core Competencies", [
                "Plant operations, manufacturing and workforce planning, inventory and working capital",
                "Operational cost control, maintenance and reliability, energy and utilities, quality assurance",
                "ERP and MIS reporting, statutory and EHS compliance, cross-functional leadership",
                "CAPEX planning, greenfield and brownfield projects, product development, scale-up and commercialisation",
            ]),
            ("Purechem Manufacturing Nigeria Ltd. | May 2024 – Present", [
                "Operations Manager | 2025 – Present. Production Manager | 2024.",
                "Coordinate production schedules, capacity, workforce, materials and technical resources across six units.",
                "Review performance across PML and PCWL, including production, stores, maintenance, quality, procurement and operating expenditure.",
                "Monitor manufacturing order release, work in progress, material requisitions, production transfers and order ageing.",
                "Oversee ABC inventory classification, stock ageing, stock coverage, reconciliation, rejected materials and disposal.",
                "Review maintenance costs, equipment downtime, changeovers, utility performance and departmental energy costs.",
                "Track labour and overtime costs, quality rejections and customer returns, and purchasing and receiving exceptions.",
                "Coordinate production, technical, R&D, quality, procurement and stores teams on troubleshooting, trials and scale-up.",
                "Coordinate statutory inspections and environmental and workplace compliance, including liaison with OGEPA.",
            ]),
            ("Selected Achievements at Purechem", [
                "Led brownfield capacity expansion through process optimisation and production debottlenecking.",
                "Secured approval for approximately USD 150,000 in CAPEX for machinery, industrial blenders and sand processing plants.",
                "Led three product development projects and commercialised laminating adhesives, achieving 100 MT in sales volume.",
                "Currently leading a greenfield polyester and polyurethane resins manufacturing project in Nigeria.",
                "Reduced batch cycle time from 36 to 28 hours, a 22% reduction.",
            ]),
            ("NPL | Plant Manager | March 2023 – May 2024", [
                "Managed plant manufacturing execution and coordinated production, technical requirements, quality and resources.",
            ]),
            ("Macro Polymers | Production Manager | Until February 2023", [
                "Managed polymer manufacturing and contributed to a 200 kg yield improvement on an 8 MT batch.",
            ]),
            ("Additional Achievements and Industry Exposure", [
                "Supported IATF and ISO audits, factory environmental clearance, and Tata, Mahindra and Mercedes-Benz customer audits.",
                "Specialty chemicals, industrial adhesives, PVA/PVC-based products, emulsions, polyester and polyurethane systems.",
                "Construction chemicals, tile adhesives, grouts, waterproofing, concrete admixtures and operational reporting for cable manufacturing.",
            ]),
            ("Education", [
                "Postgraduate Programme in Data Science & Business Analytics | The University of Texas at Austin, McCombs School of Business",
                "Bachelor of Engineering in Chemical Engineering | Swami Vivekanand Institute, Udgir",
                "Diploma in Chemical Engineering | B.L. Patil Polytechnic, MSBTE",
            ]),
        ]
        headline = "Operations Manager | Manufacturing & Plant Leadership"
        relocation = "Nigeria | Open to international relocation, with Kenya and Tanzania as priorities"
        contact = f"{self.email} | {self.phone_ng} | {self.phone_in} | linkedin.com/in/vinayak-gangan-009683215"
        markdown_sections = [
            f"## {heading}\n" + "\n".join(f"* {item}" for item in items)
            for heading, items in sections
        ]
        markdown_content = "\n\n".join([
            f"# {self.name}\n**{headline}**\n\n{relocation}\n\n{contact}",
            f"## Professional Profile\n{summary}",
            *markdown_sections,
        ])
        html_sections = "".join(
            f"<h2>{escape(heading)}</h2><ul>"
            + "".join(f"<li>{escape(item)}</li>" for item in items)
            + "</ul>"
            for heading, items in sections
        )

        # HTML optimized for both Web Preview and PDF conversion
        html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Resume - {self.name}</title>
<style>
  @page {{ size: a4 portrait; margin: 1.5cm; }}
  body {{ font-family: Helvetica, Arial, sans-serif; line-height: 1.4; color: #1e293b; font-size: 9pt; }}
  .head {{ text-align: center; border-bottom: 2px solid #1e3a8a; padding-bottom: 8px; margin-bottom: 12px; }}
  h1 {{ font-size: 18pt; color: #1e3a8a; margin: 0 0 2px 0; font-weight: bold; letter-spacing: 0.5px; }}
  .subhead {{ font-size: 8.5pt; color: #475569; }}
  h2 {{ font-size: 10.5pt; text-transform: uppercase; letter-spacing: 0.5px; color: #1e3a8a; border-bottom: 1px solid #cbd5e1; padding-bottom: 2px; margin-top: 10px; margin-bottom: 6px; font-weight: bold; }}
  p {{ font-size: 9pt; margin: 0 0 6px 0; text-align: justify; line-height: 1.35; }}
  ul {{ margin: 3px 0 8px 16px; padding: 0; }}
  li {{ font-size: 8.5pt; margin-bottom: 3px; line-height: 1.35; }}
</style>
</head>
<body>
  <div class="head">
    <h1>{self.name}</h1>
    <div class="subhead"><strong>{escape(headline)}</strong><br>{escape(relocation)}<br>{escape(contact)}</div>
  </div>
  <h2>Professional Profile</h2>
  <p>{escape(summary)}</p>
  {html_sections}
</body>
</html>
"""
        return {"markdown": markdown_content, "html": html_content}

    def save_documents(self, job_id: str, cover_letter: Dict[str, str], resume: Dict[str, str]) -> Dict[str, str]:
        """Saves generated documents as Markdown, HTML, and genuine PDF files."""
        cl_md_path = os.path.join(self.output_dir, f"{job_id}_cover_letter.md")
        cl_html_path = os.path.join(self.output_dir, f"{job_id}_cover_letter.html")
        cl_pdf_path = os.path.join(self.output_dir, f"{job_id}_cover_letter.pdf")

        cv_md_path = os.path.join(self.output_dir, f"{job_id}_resume.md")
        cv_html_path = os.path.join(self.output_dir, f"{job_id}_resume.html")
        cv_pdf_path = os.path.join(self.output_dir, f"{job_id}_resume.pdf")

        with open(cl_md_path, "w", encoding="utf-8") as f:
            f.write(cover_letter["markdown"])
        with open(cl_html_path, "w", encoding="utf-8") as f:
            f.write(cover_letter["html"])

        with open(cv_md_path, "w", encoding="utf-8") as f:
            f.write(resume["markdown"])
        with open(cv_html_path, "w", encoding="utf-8") as f:
            f.write(resume["html"])

        # Generate genuine PDF for Cover Letter
        try:
            with open(cl_pdf_path, "wb") as f_pdf:
                pisa.CreatePDF(cover_letter["html"], dest=f_pdf)
        except Exception as e:
            print(f"Error generating Cover Letter PDF: {e}")

        # Generate genuine PDF for Resume
        try:
            with open(cv_pdf_path, "wb") as f_pdf:
                pisa.CreatePDF(resume["html"], dest=f_pdf)
        except Exception as e:
            print(f"Error generating Resume PDF: {e}")

        return {
            "cover_letter_md": cl_md_path,
            "cover_letter_html": cl_html_path,
            "cover_letter_pdf": cl_pdf_path,
            "resume_md": cv_md_path,
            "resume_html": cv_html_path,
            "resume_pdf": cv_pdf_path
        }
