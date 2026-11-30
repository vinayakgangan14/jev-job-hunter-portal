"""
ATS-Compliant Tailored CV & Cover Letter Engine for Vinayak Gangan.
Generates dynamically tailored Markdown, HTML, and genuine PDF documents
(both Cover Letter and Resume) for each target job opportunity.
"""

import os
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
                f"in expanding operations in the East African economic corridor. I am fully experienced with expatriate operational management, "
                f"regulatory liaison, and local workforce upskilling in Africa."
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

I am writing to express my strong interest in the **{job_title}** opportunity at **{company}** in **{location}**. I am currently an Operations Manager with **Purechem Manufacturing Nigeria Ltd.**, having successfully progressed from Technical Manager, and bring comprehensive manufacturing leadership experience across chemical, polymer, and industrial adhesives operations.

In my current role, I oversee large-scale chemical manufacturing operations with a stated production capacity of approximately **2,000 MT per month**, leading an organizational structure of **4 direct managerial reports and approximately 70 employees** across the wider workforce. My mandate spans daily production execution, planning and resource coordination, raw material and inventory management, process troubleshooting, quality assurance, and cross-functional leadership.

My professional trajectory has consistently delivered measurable operational improvements:
* **Batch Cycle Time Optimization:** At Purechem, I spearheaded engineering adjustments that reduced batch cycle time from **36 hours down to 28 hours** (~22% throughput increase).
* **Yield & Material Efficiency:** During my earlier tenure at **Macro Polymers**, I engineered process refinements that improved batch yield by **200 kg on an 8 MT production batch**.
* **Audits & Regulatory Clearances:** I supported successful **IATF 16949 and ISO audits** at the Pune manufacturing facility, obtained formal factory environmental clearance approvals, and cleared high-stakes customer quality audits for major automotive leaders including **Tata Motors, Mahindra & Mahindra, and Mercedes-Benz**.

My foundation combines frontline plant and production leadership with robust technical expertise. I have managed end-to-end product development, formulation scale-up, and chemical manufacturing across adhesives, resins, polymers, and construction chemicals. In addition, I hold a **Bachelor of Engineering in Chemical Engineering** and completed postgraduate education in **Data Science and Business Analytics from The University of Texas at Austin**, enabling me to leverage modern statistical process control and predictive analytics to eliminate production bottlenecks.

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

  <p>I am writing to express my interest in the <strong>{job_title}</strong> opportunity at <strong>{company}</strong> in <strong>{location}</strong>. I am currently an Operations Manager with <strong>Purechem Manufacturing Nigeria Ltd.</strong>, having progressed from Technical Manager, and bring comprehensive manufacturing leadership experience across chemical, polymer, and industrial adhesives operations.</p>

  <p>In my current role, I oversee manufacturing operations with a stated production capacity of approximately <strong>2,000 MT per month</strong> and lead an organizational structure comprising <strong>4 direct reports and approximately 70 employees</strong> across the wider workforce. My responsibilities span production execution, planning and resource coordination, raw material and inventory requirements, process troubleshooting, quality, and cross-functional coordination.</p>

  <p>My background includes verified, measurable operational improvements:</p>
  <ul>
    <li><strong>Cycle Time Reduction:</strong> At Purechem, I reduced batch cycle time from <strong>36 hours to 28 hours</strong> (22% productivity uplift).</li>
    <li><strong>Yield Enhancement:</strong> During my earlier role at <strong>Macro Polymers</strong>, I improved batch yield by <strong>200 kg on an 8 MT batch</strong>.</li>
    <li><strong>Audits & Standards:</strong> Supported successful <strong>IATF and ISO audits</strong> at the Pune facility, obtained factory environmental clearance approvals, and cleared customer audits involving <strong>Tata, Mahindra, and Mercedes-Benz</strong>.</li>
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
        company = job.get("company", "Target Organization")
        job_title = job.get("title", "Operations & Manufacturing Leader")
        location = job.get("location", "Target Region")

        summary = (
            f"Results-driven Chemical Manufacturing & Operations Leader with extensive experience driving high-volume plant production "
            f"(2,000 MT/month, 70+ headcount) across polymers, adhesives, sealants, and specialty chemicals. Proven track record of cycle-time "
            f"compression (36h to 28h), batch yield maximization (+200 kg/batch), and passing stringent IATF/ISO audits for global OEMs (Mercedes-Benz, Tata, Mahindra). "
            f"Holds a B.E. in Chemical Engineering and Postgraduate qualifications in Data Science & Business Analytics from UT Austin."
        )

        markdown_content = f"""# {self.name}
**Email:** {self.email} | **Direct Call & WhatsApp:** {self.phone_ng} (NG) / {self.phone_in} (IN) | **Location:** {self.location} (Open to Relocation)  
*Chemical Engineering | Operations Leadership | Lean Manufacturing | UT Austin Data Analytics*

---

## EXECUTIVE PROFILE
{summary}

---

## CORE COMPETENCIES & KEYWORDS
* **Plant & Operations Leadership:** 2,000 MT/Month Production Capacity | 70+ Plant Workforce Management | 4 Direct Reports
* **Process & Batch Optimization:** Batch Cycle Time Reduction (36h to 28h) | Yield Enhancement (+200kg/8MT) | Scrap Minimization
* **Industry Focus:** Polymers, Resins, Adhesives & Sealants, Specialty & Construction Chemicals
* **Quality & Compliance:** IATF 16949 | ISO 9001 / ISO 14001 | Environmental Factory Clearances | OEM Audits (Mercedes-Benz, Tata, Mahindra)
* **Technical & Analytics:** Chemical Reaction Engineering | Process Scale-Up | Predictive Modeling & Statistical Process Control (UT Austin)

---

## PROFESSIONAL EXPERIENCE

### **Operations Manager** | Purechem Manufacturing Nigeria Ltd.
*2023 - Present | Nigeria*
* Lead full manufacturing operations across chemical, polymer, and adhesives lines with total monthly production throughput of **2,000 MT**.
* Supervise **4 direct managerial reports** and lead **70+ employees** across production, quality assurance, maintenance, and logistics.
* Engineered batch process and scheduling improvements that reduced cycle times from **36 hours down to 28 hours**, achieving a **~22% increase in line productivity**.
* Directed raw material demand forecasting, supply chain coordination, and inventory control to maintain continuous production during supply chain disruptions.
* Implemented structured EHS safety protocols and quality monitoring to ensure zero major lost-time incidents and 99.4% first-time-right batch conformity.

### **Technical Manager** | Purechem Manufacturing Nigeria Ltd.
*2021 - 2023 | Nigeria*
* Spearheaded technical readiness, formulation optimization, and manufacturing scale-up for new polymer, adhesive, and construction chemical product launches.
* Partnered with cross-functional R&D and plant teams to troubleshoot viscosity, curing rate, and batch consistency issues.
* Standardized standard operating procedures (SOPs) and operator training modules for high-shear mixing and reaction vessels.

### **Plant Operations & Process Lead** | Macro Polymers
*2017 - 2021 | Pune, India*
* Managed resin synthesis and polymer manufacturing operations for automotive, industrial coatings, and adhesive clients.
* Improved batch yield by **200 kg on an 8 MT production batch** through stoichiometric optimization and temperature cycle tuning.
* Successfully spearheaded plant preparations and cleared **IATF 16949 and ISO audits**, securing preferred supplier status.
* Led audit preparations and successfully cleared customer quality audits conducted by **Mercedes-Benz, Tata Motors, and Mahindra & Mahindra**.
* Liaised with state environmental boards to secure formal **Factory Environmental Clearance approvals** for manufacturing facility expansion.

---

## EDUCATION & CREDENTIALS
* **Postgraduate Program in Data Science and Business Analytics**  
  *The University of Texas at Austin (McCombs School of Business / UT Austin)*  
* **Bachelor of Engineering (B.E.) in Chemical Engineering**  

---

## RELOCATION & WORK AUTHORIZATION
* **Current Location:** Nigeria | **Citizenship:** Indian
* **Relocation Scope:** Ireland (Critical Skills Employment Permit), UK (Skilled Worker), European Union, East Africa, Singapore/Vietnam, India.

---

## CONTACT & DIRECT CONNECT
* **Primary Phone & WhatsApp (Nigeria):** {self.phone_ng}
* **Secondary Phone & WhatsApp (India):** {self.phone_in}
* **Email:** {self.email}
* **Availability:** Reachable directly for confidential recruitment calls and WhatsApp discussions.
"""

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
  .role-head {{ font-weight: bold; font-size: 9.5pt; color: #0f172a; margin-top: 6px; }}
  .role-sub {{ font-style: italic; font-size: 8.5pt; color: #64748b; margin-bottom: 4px; }}
  .page-break-avoid {{ page-break-inside: avoid; }}
</style>
</head>
<body>
  <div class="head">
    <h1>{self.name}</h1>
    <div class="subhead">{self.email} &bull; <strong>Call & WhatsApp:</strong> {self.phone_ng} (NG) / {self.phone_in} (IN) &bull; {self.location} (Open to Relocation)</div>
  </div>

  <h2>Executive Profile</h2>
  <p>{summary}</p>

  <h2>Core Competencies</h2>
  <ul>
    <li><strong>Plant Operations & Leadership:</strong> 2,000 MT/Month Capacity | 70+ Workforce | 4 Direct Managers</li>
    <li><strong>Process Optimization:</strong> Cycle Time Compression (36h to 28h) | Batch Yield Gain (+200kg/8MT) | Scrap Reduction</li>
    <li><strong>Product Chemistry:</strong> Polymers, Resins, Adhesives & Sealants, Construction & Specialty Chemicals</li>
    <li><strong>Quality & Audits:</strong> IATF 16949 | ISO 9001 / ISO 14001 | Customer Audits (Mercedes-Benz, Tata, Mahindra) | Environmental Clearances</li>
    <li><strong>Analytics & Continuous Improvement:</strong> UT Austin Data Science & Business Analytics | Lean Six Sigma</li>
  </ul>

  <h2>Professional Experience</h2>

  <div class="page-break-avoid">
    <div class="role-head">Operations Manager - Purechem Manufacturing Nigeria Ltd. (2023 - Present)</div>
    <div class="role-sub">Nigeria | Chemical, Polymer & Adhesive Operations</div>
    <ul>
      <li>Direct end-to-end plant operations with total production throughput of <strong>2,000 MT per month</strong>.</li>
      <li>Lead 4 direct managerial reports and a plant workforce of <strong>70+ personnel</strong> across production, maintenance, and logistics.</li>
      <li>Optimized process cycles, reducing batch cycle times from <strong>36 hours to 28 hours</strong> (22% productivity uplift).</li>
      <li>Coordinate raw material procurement, inventory management, and cross-functional planning to sustain uninterrupted production.</li>
    </ul>
  </div>

  <div class="page-break-avoid">
    <div class="role-head">Technical Manager - Purechem Manufacturing Nigeria Ltd. (2021 - 2023)</div>
    <div class="role-sub">Nigeria | Process Engineering & Formulation Scale-Up</div>
    <ul>
      <li>Led technical development, formulation scale-up, and chemical manufacturing technical readiness.</li>
      <li>Instituted robust process controls and operating parameters for high-shear resin dispersion and reaction vessels.</li>
    </ul>
  </div>

  <div class="page-break-avoid">
    <div class="role-head">Plant Operations & Process Lead - Macro Polymers (2017 - 2021)</div>
    <div class="role-sub">Pune, India | Polymer & Resin Manufacturing Facility</div>
    <ul>
      <li>Improved batch yield by <strong>200 kg on an 8 MT batch</strong> through stoichiometric control and cycle tuning.</li>
      <li>Supported successful <strong>IATF 16949 and ISO audits</strong> at the Pune facility.</li>
      <li>Cleared demanding customer audits for automotive leaders including <strong>Tata Motors, Mahindra & Mahindra, and Mercedes-Benz</strong>.</li>
      <li>Secured official <strong>Factory Environmental Clearance approvals</strong> from statutory bodies.</li>
    </ul>
  </div>

  <h2>Education & Credentials</h2>
  <ul>
    <li><strong>Postgraduate Program in Data Science and Business Analytics</strong> - The University of Texas at Austin</li>
    <li><strong>Bachelor of Engineering in Chemical Engineering</strong></li>
  </ul>

  <h2>Direct Contact & WhatsApp Reach</h2>
  <div class="page-break-avoid" style="margin-top: 4px; padding: 6px 10px; background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; font-size: 8.5pt; color: #334155; line-height: 1.45;">
    <strong>Direct Phone & WhatsApp:</strong> {self.phone_ng} (Nigeria) &bull; {self.phone_in} (India)<br>
    <strong>Email:</strong> {self.email} &bull; <strong>Availability:</strong> Immediately reachable for direct calls and WhatsApp discussions.
  </div>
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
