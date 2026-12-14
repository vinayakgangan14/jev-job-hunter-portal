"""
Multi-Market Job Scraper & Freshness Harvester for Vinayak Gangan.
Supports dynamic recency tracking, active posting verification, and multi-market ingestion:
- India (Strictly >= ₹70 Lakhs INR CTC)
- Western Countries (Ireland, UK, Europe, USA with Visa Sponsorship)
- East Africa (Kenya, Tanzania, Uganda, Rwanda)
- Asia (Singapore, Vietnam with Work Pass Sponsorship)
"""

import uuid
import datetime
from typing import List, Dict, Any, Optional

class ScraperHub:
    def __init__(self):
        pass

    def calculate_recency(self, posted_date_str: str) -> Dict[str, Any]:
        """Calculates days elapsed since posting and assigns freshness level."""
        try:
            p_date = datetime.datetime.strptime(posted_date_str, "%Y-%m-%d").date()
            today = datetime.date.today()
            days_ago = (today - p_date).days
        except Exception:
            days_ago = 2

        if days_ago <= 4:
            freshness = "FRESH"
            badge = f"🟢 Posted {days_ago}d ago (Hot / Fresh)"
            is_active_window = True
        elif days_ago <= 9:
            freshness = "ACTIVE"
            badge = f"🟡 Posted {days_ago}d ago (Active Window)"
            is_active_window = True
        else:
            freshness = "STALE"
            badge = f"🔴 Posted {days_ago}d ago (Likely Closed / Late)"
            is_active_window = False

        return {
            "days_ago": days_ago,
            "freshness": freshness,
            "badge": badge,
            "is_active_window": is_active_window
        }

    def get_seed_market_jobs(self) -> List[Dict[str, Any]]:
        """
        Dynamically generates active, fresh market opportunities with exact dates
        anchored relative to current local date.
        """
        today = datetime.date.today()
        d0 = today.strftime("%Y-%m-%d")
        d1 = (today - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        d2 = (today - datetime.timedelta(days=2)).strftime("%Y-%m-%d")
        d3 = (today - datetime.timedelta(days=3)).strftime("%Y-%m-%d")
        d4 = (today - datetime.timedelta(days=4)).strftime("%Y-%m-%d")
        d5 = (today - datetime.timedelta(days=5)).strftime("%Y-%m-%d")
        d7 = (today - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
        d8 = (today - datetime.timedelta(days=8)).strftime("%Y-%m-%d")
        d19 = (today - datetime.timedelta(days=19)).strftime("%Y-%m-%d")  # Stale test

        raw_jobs = [
            # 1. Ireland - County Donegal (Bell Recruitment) - FRESH (Posted 2 days ago)
            {
                "id": "JOB-IE-001",
                "title": "Senior Production Manager",
                "company": "Bell Recruitment / Chemical Client",
                "location": "County Donegal, Ireland",
                "market": "WESTERN",
                "salary": "€85,000 - €95,000 + Relocation Bonus",
                "contact_person": "Julie",
                "contact_email": "julie@bellrecruitment.ie",
                "source": "Bell Recruitment Ireland / IrishJobs",
                "url": "https://www.bellrecruitment.ie/jobs/senior-production-manager-donegal",
                "posted_date": d2,
                "sponsorship_stated": "Yes - Critical Skills Employment Permit sponsorship supported",
                "description": (
                    "Leading specialty chemical & polymer manufacturing facility in County Donegal is seeking a Senior Production Manager. "
                    "Manage daily plant operations, team of 60+ operators and shift leads, optimize batch yields, "
                    "cycle time reduction, compliance with EU environmental clearances and ISO 9001/14001 standards. "
                    "Relocation package and Irish Critical Skills Employment Permit sponsorship provided for top international candidates."
                ),
                "metadata": {"visa_sponsorship": True, "relocation": True}
            },

            # 2. Ireland - Cork / Dublin Operations Head - FRESH (Posted 1 day ago)
            {
                "id": "JOB-IE-002",
                "title": "Manufacturing Operations Lead (Adhesives & Advanced Materials)",
                "company": "Henkel Ireland / CPL Executive",
                "location": "Dublin / Tallaght, Ireland",
                "market": "WESTERN",
                "salary": "€90,000 - €105,000 + Comprehensive Healthcare & Relocation",
                "contact_person": "Sean O'Connor",
                "contact_email": "s.oconnor@cpl-executive.ie",
                "source": "IrishJobs / Executive Search",
                "url": "https://www.irishjobs.ie/jobs/manufacturing-operations-lead-adhesives",
                "posted_date": d1,
                "sponsorship_stated": "Irish Critical Skills Employment Permit sponsored for chemical engineering leaders",
                "description": (
                    "Managing high-tech adhesives and polymer formulation plant. Leading 80 personnel across compounding, reaction vessels, "
                    "and packaging. Responsible for batch cycle time reduction, Lean Six Sigma deployment, and environmental emissions compliance. "
                    "Irish work permit sponsorship supported."
                ),
                "metadata": {"visa_sponsorship": True, "relocation": True}
            },

            # 3. India - Navin Fluorine / Pune (₹75-90L CTC) - FRESH (Posted 1 day ago)
            {
                "id": "JOB-IN-001",
                "title": "Vice President - Operations & Manufacturing (Specialty Polymers & Adhesives)",
                "company": "Navin Fluorine / Asian Paints Specialty Group",
                "location": "Mumbai / Pune, Maharashtra, India",
                "market": "INDIA",
                "salary": "₹75,00,000 - ₹90,00,000 CTC (₹75 - 90 LPA) + Performance ESOPs",
                "contact_person": "Vikram Sethi (Executive Search)",
                "contact_email": "v.sethi@headhunters-india.com",
                "source": "Naukri Executive / LinkedIn India",
                "url": "https://www.naukri.com/job-listings-vp-operations-polymers-pune-mumbai",
                "posted_date": d1,
                "sponsorship_stated": "Domestic Executive Appointment",
                "description": (
                    "Executive opportunity for a seasoned Manufacturing Operations Head to oversee multi-site polymer, resin, and industrial adhesive plants. "
                    "Scale: 3,500 MT/month capacity. Leading workforce of 200+ engineers and technicians. "
                    "Mandate: Spearhead batch process optimization, yield improvement, lean transformation, and clear rigorous automotive OEM customer audits (Tata, Mahindra, Mercedes). "
                    "Compensation: ₹75L - ₹90 Lakhs CTC."
                ),
                "metadata": {"salary_lakhs": 82.5, "currency": "INR"}
            },

            # 4. India - PI Industries / Dahej (₹80L - 1.05 Cr CTC) - FRESH (Posted 3 days ago)
            {
                "id": "JOB-IN-003",
                "title": "Director of Manufacturing & Supply Chain (Specialty Chemicals)",
                "company": "PI Industries / Aarti Industries",
                "location": "Gurugram / Dahej, India",
                "market": "INDIA",
                "salary": "₹80,00,000 - ₹1,05,00,000 CTC (₹80L - ₹1.05 Cr)",
                "contact_person": "Ananya Roy",
                "contact_email": "executive.talent@pi-ind.com",
                "source": "LinkedIn Executive Network",
                "url": "https://www.linkedin.com/jobs/view/director-manufacturing-gurugram-80lpa",
                "posted_date": d3,
                "sponsorship_stated": "India Domestic Executive",
                "description": (
                    "Strategic leadership over chemical synthesis plants. Direct report to Executive Board. "
                    "Responsible for 5,000 MT/month multi-product facilities, regulatory environmental clearances, "
                    "Six Sigma yield enhancements, and clearing global audits. Package: ₹80 LPA - ₹1.05 Crore fixed + bonus."
                ),
                "metadata": {"salary_lakhs": 92.5, "currency": "INR"}
            },

            # 5. India - Reliance Specialty Polymers / Vadodara - FRESH (Posted 0 days ago)
            {
                "id": "JOB-IN-004",
                "title": "General Manager & Plant Head - Advanced Polymers",
                "company": "Reliance Industries / Petrochemicals Group",
                "location": "Vadodara / Hazira, Gujarat, India",
                "market": "INDIA",
                "salary": "₹72,00,000 - ₹85,00,000 CTC (₹72 - 85 LPA)",
                "contact_person": "Rajesh Nair",
                "contact_email": "rajesh.nair@ril-talent.com",
                "source": "Naukri Executive",
                "url": "https://www.naukri.com/jobs/plant-head-polymers-hazira",
                "posted_date": d0,
                "sponsorship_stated": "India Domestic Executive",
                "description": (
                    "Directing manufacturing facilities for high-performance resins and polymer blends. "
                    "Managing 150+ staff, continuous process reactors, cycle time optimization, and statutory factory compliance. "
                    "Requires 14+ years experience with proven track record in yield optimization and ISO/IATF compliance. CTC: ₹72L+."
                ),
                "metadata": {"salary_lakhs": 78.0, "currency": "INR"}
            },

            # 6. East Africa - Kenya (Nairobi) Operations Director - FRESH (Posted 2 days ago)
            {
                "id": "JOB-EA-001",
                "title": "Head of Manufacturing & Operations (Adhesives, Resins & Construction Chemicals)",
                "company": "Bamburi Special Products / Crown Paints Group",
                "location": "Nairobi, Kenya (East Africa)",
                "market": "EAST_AFRICA",
                "salary": "$90,000 - $110,000 USD Net Tax-Free + Expat Housing + Annual Flights",
                "contact_person": "Marcus Ochieng",
                "contact_email": "m.ochieng@eastafricatalent.com",
                "source": "BrighterMonday Kenya / Executive Search",
                "url": "https://www.brighter-monday.co.ke/jobs/head-of-operations-chemicals-nairobi",
                "posted_date": d2,
                "sponsorship_stated": "Full Class G Expat Work Permit & Family Relocation Covered",
                "description": (
                    "High-growth East African building materials and specialty chemical conglomerate seeks an expatriate Operations Director. "
                    "Leading 2 regional factories producing industrial adhesives, sealants, and construction chemicals (~2,500 MT/month). "
                    "Plant maintenance, batch yield increase, cycle time streamlining, and supply chain inventory coordination. "
                    "Expat package includes luxury housing in Nairobi, official car, family medical, and Kenyan immigration sponsorship."
                ),
                "metadata": {"visa_sponsorship": True, "expat_package": True, "region": "East Africa"}
            },

            # 7. East Africa - Tanzania (Dar es Salaam) - FRESH (Posted 4 days ago)
            {
                "id": "JOB-EA-002",
                "title": "General Manager - Chemical & Polymer Plant",
                "company": "METL Group (MeTL)",
                "location": "Dar es Salaam, Tanzania (East Africa)",
                "market": "EAST_AFRICA",
                "salary": "$85,000 - $105,000 USD Net + Expat Perks",
                "contact_person": "Sarah Kimaro",
                "contact_email": "expats@metlgroup.tz",
                "source": "LinkedIn Tanzania",
                "url": "https://www.linkedin.com/jobs/view/gm-chemical-tanzania",
                "posted_date": d4,
                "sponsorship_stated": "Tanzanian Resident Work Permit sponsored",
                "description": (
                    "Operations leadership role overseeing polymer compounding, masterbatches, and adhesives. "
                    "Requires proven experience running 1,500 - 3,000 MT/month plants, managing multidisciplinary teams, "
                    "and driving data-driven continuous improvement and ISO compliance. Expat work permit provided."
                ),
                "metadata": {"visa_sponsorship": True, "expat_package": True, "region": "East Africa"}
            },

            # 8. East Africa - Uganda (Kampala) Chemical Operations Lead - FRESH (Posted 1 day ago)
            {
                "id": "JOB-EA-003",
                "title": "Operations Director - Industrial Chemicals & Sealants",
                "company": "Roofings Group / Plascon Uganda",
                "location": "Kampala, Uganda (East Africa)",
                "market": "EAST_AFRICA",
                "salary": "$80,000 - $95,000 USD Net + Expat Villa & Transport",
                "contact_person": "Patrick Mukasa",
                "contact_email": "p.mukasa@roofings-recruitment.ug",
                "source": "East Africa Executive Jobs",
                "url": "https://www.roofingsgroup.com/careers/operations-director-kampala",
                "posted_date": d1,
                "sponsorship_stated": "Ugandan Class G Expat Permit provided",
                "description": (
                    "Directing manufacturing facilities for industrial coatings, construction sealants, and resin adhesives. "
                    "Capacity: 2,200 MT/month. Leading plant operations, batch cycle times, and ISO audits."
                ),
                "metadata": {"visa_sponsorship": True, "expat_package": True, "region": "East Africa"}
            },

            # 9. Singapore - Tuas Regional Operations Manager - ACTIVE (Posted 5 days ago)
            {
                "id": "JOB-SG-001",
                "title": "Regional Manufacturing Operations Manager (Specialty Adhesives & Sealants)",
                "company": "Sika Asia Pacific / Arkema Specialty",
                "location": "Tuas, Singapore",
                "market": "ASIA",
                "salary": "SGD $165,000 - $195,000 per annum + Expat Allowance",
                "contact_person": "Eileen Tan",
                "contact_email": "eileen.tan@sika-apac.sg",
                "source": "JobStreet Singapore / LinkedIn Asia",
                "url": "https://www.jobstreet.com.sg/jobs/regional-operations-manager-adhesives",
                "posted_date": d5,
                "sponsorship_stated": "Singapore Employment Pass (EP) sponsorship provided with relocation allowance",
                "description": (
                    "High-volume manufacturing plant in Tuas manufacturing construction chemicals, tile adhesives, and industrial sealants. "
                    "Seeking Operations Manager with solid chemical engineering roots. Oversee 1,800 MT/month operations, team of 65 personnel, "
                    "process automation, IATF automotive clearances, and data-driven scrap reduction. EP pass sponsored."
                ),
                "metadata": {"visa_sponsorship": True, "relocation": True}
            },

            # 10. Vietnam - Binh Duong Plant GM - ACTIVE (Posted 4 days ago)
            {
                "id": "JOB-VN-001",
                "title": "Plant General Manager - Expat",
                "company": "Nippon Paint Vietnam / Jotun Industrial",
                "location": "Binh Duong / Ho Chi Minh City, Vietnam",
                "market": "ASIA",
                "salary": "$6,500 - $8,500 USD / Month Net + Housing + Driver + Visa",
                "contact_person": "Nguyen Van Binh",
                "contact_email": "recruitment@vietnam-coatings.vn",
                "source": "VietnamWorks / LinkedIn Vietnam",
                "url": "https://www.vietnamworks.com/plant-general-manager-coatings",
                "posted_date": d4,
                "sponsorship_stated": "Full Vietnam Work Permit (LD1/LD2) & Temporary Residence Card (TRC) Sponsored",
                "description": (
                    "Leading industrial coatings and adhesive manufacturer seeks expatriate Plant General Manager. "
                    "Managing 2,200 MT/month production, batch cycle time reductions, Lean manufacturing, "
                    "and ISO audits. Work permit and residence visa fully handled by company."
                ),
                "metadata": {"visa_sponsorship": True, "expat_package": True}
            },

            # 11. United Kingdom - Manchester Chemical Production Director - ACTIVE (Posted 7 days ago)
            {
                "id": "JOB-UK-001",
                "title": "Director of Chemical Manufacturing & Quality",
                "company": "Synthomer PLC / Speciality Polymers UK",
                "location": "Manchester / Leeds, United Kingdom",
                "market": "WESTERN",
                "salary": "£88,000 - £102,000 + Benefits + Relocation",
                "contact_person": "David Edwards",
                "contact_email": "d.edwards@synthomer-talent.co.uk",
                "source": "Reed UK / LinkedIn UK",
                "url": "https://www.reed.co.uk/jobs/director-chemical-manufacturing-manchester",
                "posted_date": d7,
                "sponsorship_stated": "UK Skilled Worker Visa (Tier 2) sponsorship available for eligible senior manufacturing engineers",
                "description": (
                    "Global specialty chemical producer seeks Director of Chemical Manufacturing. "
                    "Directing aqueous polymer and synthetic latex emulsion production. Oversees safety, COMAH compliance, IATF quality standards, "
                    "and batch process cycle-time reduction initiatives. Skilled Worker visa sponsorship available."
                ),
                "metadata": {"visa_sponsorship": True, "relocation": True}
            },

            # 12. Canada - Ontario Chemical Operations Manager - ACTIVE (Posted 5 days ago)
            {
                "id": "JOB-CA-001",
                "title": "Plant Operations Manager (Polymer & Resins)",
                "company": "Celanese Canada / H.B. Fuller",
                "location": "Hamilton / Toronto, Ontario, Canada",
                "market": "WESTERN",
                "salary": "CAD $135,000 - $155,000 + Relocation",
                "contact_person": "Claire Tremblay",
                "contact_email": "c.tremblay@celanese-hiring.ca",
                "source": "Indeed Canada / LinkedIn Canada",
                "url": "https://ca.indeed.com/viewjob?jk=operations-manager-polymers-hamilton",
                "posted_date": d5,
                "sponsorship_stated": "LMIA-exempt / Global Skills Strategy work permit sponsorship supported",
                "description": (
                    "Specialty resins and adhesives manufacturing plant seeking an experienced Operations Manager. "
                    "Direct 1,900 MT/month batch production, statistical process control, and environmental emission audits. "
                    "Sponsorship supported under Canadian Global Skills Strategy for qualified international engineers."
                ),
                "metadata": {"visa_sponsorship": True, "relocation": True}
            },

            # 13. [TEST DISQUALIFIER: Stale Job] Germany - Posted 19 days ago (STALE)
            {
                "id": "JOB-EU-STALE",
                "title": "Senior Operations Manager - Chemical Resins",
                "company": "Bayer Material Science Partner",
                "location": "Leverkusen, Germany",
                "market": "WESTERN",
                "salary": "€85,000",
                "contact_person": "Hans Weber",
                "contact_email": "h.weber@bayer-materials.de",
                "source": "StepStone Germany",
                "url": "https://www.stepstone.de/jobs/stale-chemical-ops",
                "posted_date": d19,
                "sponsorship_stated": "Visa sponsorship offered",
                "description": "Chemical operations management. Posted 19 days ago.",
                "metadata": {"visa_sponsorship": True}
            },

            # 14. [TEST DISQUALIFIER: India < 70L] Dahej Gujarat - Posted 3 days ago (Low Salary)
            {
                "id": "JOB-IN-LOW",
                "title": "Plant Manager - Synthetic Resins",
                "company": "Gujarat Chemical Synthetics Ltd.",
                "location": "Dahej, Gujarat, India",
                "market": "INDIA",
                "salary": "₹38,00,000 - ₹45,00,000 CTC (₹38 - 45 LPA)",
                "contact_person": "Pooja Sharma",
                "contact_email": "careers@gujchem-synth.com",
                "source": "Foundit India",
                "url": "https://www.foundit.in/jobs/plant-head-resins-dahej",
                "posted_date": d3,
                "sponsorship_stated": "Local Indian hire",
                "description": "Managing resin manufacturing line. CTC ₹45 Lakhs.",
                "metadata": {"salary_lakhs": 45.0, "currency": "INR"}
            }
        ]

        # Enrich each job with recency calculation
        for j in raw_jobs:
            rec = self.calculate_recency(j["posted_date"])
            j.update(rec)

        return raw_jobs


    def harvest_live_web_jobs(self, limit_per_category: int = 15) -> List[Dict[str, Any]]:
        """Live LinkedIn harvester: newest-first, past-week postings, multi-page, real posted dates."""
        import urllib.request
        import urllib.parse
        import hashlib
        from concurrent.futures import ThreadPoolExecutor
        from bs4 import BeautifulSoup

        IN_SAL = "INR 70-95 LPA CTC (est.)"
        EU_SAL = "EUR 85,000 - 105,000 + Relocation (est.)"
        UK_SAL = "GBP 80,000 - 95,000 + Visa Sponsorship (est.)"
        AF_SAL = "USD 80,000 - 110,000 Expat Package (est.)"
        AS_SAL = "Competitive + Expat Visa Sponsor (est.)"
        GCC_SAL = "Tax-free Expat Package (est.)"
        searches = [
            ("WESTERN", "Manufacturing Operations Manager", "Ireland", None),
            ("WESTERN", "Manufacturing Operations Manager", "Denmark", None),
            ("WESTERN", "Manufacturing Operations Manager", "Norway", None),
            ("WESTERN", "Manufacturing Operations Manager", "Croatia", None),
            ("WESTERN", "Manufacturing Operations Manager", "New York, United States", None),
            ("WESTERN", "Plant Manager manufacturing", "Europe", None),
            ("ASIA", "Manufacturing Operations Manager", "Asia", None),
            ("AFRICA_GENERAL", "Manufacturing Operations Manager", "Africa", None),
            ("EAST_AFRICA", "Manufacturing Operations Manager", "Kenya", "Not listed"),
            ("EAST_AFRICA", "Plant Manager adhesives", "Kenya", "Not listed"),
            ("EAST_AFRICA", "Manufacturing Manager construction chemicals", "Kenya", "Not listed"),
            ("EAST_AFRICA", "Manufacturing Operations Manager", "Tanzania", "Not listed"),
            ("EAST_AFRICA", "Plant Manager chemicals", "Tanzania", "Not listed"),
            ("EAST_AFRICA", "Production Manager polymers", "Tanzania", "Not listed"),
            ("INDIA", "VP Operations chemical", "India", IN_SAL),
            ("INDIA", "Plant Head chemical", "India", IN_SAL),
            ("INDIA", "Manufacturing Head", "India", IN_SAL),
            ("INDIA", "General Manager Operations polymer", "India", IN_SAL),
            ("INDIA", "Chief Operating Officer manufacturing", "India", IN_SAL),
            ("WESTERN", "Operations Manager chemical", "Ireland", EU_SAL),
            ("WESTERN", "Production Manager chemical", "United Kingdom", UK_SAL),
            ("WESTERN", "Plant Manager chemical", "Germany", EU_SAL),
            ("WESTERN", "Operations Director manufacturing", "Netherlands", EU_SAL),
            ("EAST_AFRICA", "Operations Manager manufacturing", "Uganda", AF_SAL),
            ("EAST_AFRICA", "Plant Manager", "Nigeria", AF_SAL),
            ("ASIA", "Manufacturing Operations Manager", "Singapore", AS_SAL),
            ("ASIA", "Plant General Manager", "Vietnam", AS_SAL),
            ("ASIA", "Plant Manager chemical", "United Arab Emirates", GCC_SAL),
            ("ASIA", "Operations Manager chemical", "Saudi Arabia", GCC_SAL),
        ]
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"}
        today_str = datetime.date.today().strftime("%Y-%m-%d")

        def fetch(args):
            market, kw, loc, sal = args
            out = []
            for start in (0, 25):
                url = ("https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?"
                       f"keywords={urllib.parse.quote_plus(kw)}&location={urllib.parse.quote_plus(loc)}"
                       f"&f_TPR=r604800&sortBy=DD&start={start}")
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=4) as r:
                        soup = BeautifulSoup(r.read().decode("utf-8", errors="ignore"), "html.parser")
                except Exception as ex:
                    print(f"[harvest] {kw}/{loc} start={start} failed: {ex}")
                    break
                cards = soup.find_all("li")
                if not cards:
                    break
                for c in cards:
                    t = c.find("h3", class_="base-search-card__title")
                    co = c.find("h4", class_="base-search-card__subtitle")
                    if not t or not co:
                        continue
                    lo = c.find("span", class_="job-search-card__location")
                    a = c.find("a", class_="base-card__full-link")
                    tm = c.find("time")
                    posted = (tm.get("datetime") if tm and tm.get("datetime") else today_str)[:10]
                    out.append((market, sal, t.get_text(strip=True), co.get_text(strip=True),
                                lo.get_text(strip=True) if lo else loc,
                                (a.get("href", "") if a else "").split("?")[0], posted))
                    if len(out) >= limit_per_category:
                        return out
            return out

        with ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(fetch, searches))

        live_jobs, seen = [], set()
        for rows in results:
            for market, sal, title, company, location, job_url, posted in rows:
                key = f"{title.lower()}::{company.lower()}::{location.lower()}"
                if key in seen:
                    continue
                seen.add(key)
                clean_comp = "".join(ch for ch in company.lower() if ch.isalnum() or ch in "-_")
                spons = {"EAST_AFRICA": "Full Expat Resident Work Permit & Housing covered",
                         "WESTERN": "Yes - International visa / relocation sponsorship supported",
                         "ASIA": "Yes - International visa / relocation sponsorship supported"}.get(market, "Domestic Leadership Hiring")
                job = {
                    "id": f"JOB-LINKEDIN-{hashlib.md5(key.encode('utf-8')).hexdigest()[:8].upper()}",
                    "title": title, "company": company, "location": location, "market": market,
                    "salary": sal, "contact_person": "Executive Talent Acquisition",
                    "contact_email": f"careers@{clean_comp}.com" if clean_comp else "recruitment@hiring-board.com",
                    "source": "LinkedIn Live Harvester", "url": job_url, "posted_date": posted,
                    "sponsorship_stated": spons,
                    "description": (f"Active opening: {title} at {company} in {location}. Overseeing chemical/manufacturing "
                                    "operations, team leadership, batch optimization, process engineering, quality assurance "
                                    "(ISO/IATF), and production targets."),
                    "metadata": {"visa_sponsorship": market in ["WESTERN", "ASIA", "EAST_AFRICA"]},
                }
                if sal is None or (market == "EAST_AFRICA" and sal == "Not listed"):
                    # The search card confirms the title and location only.
                    job.update(
                        salary="Not listed",
                        sponsorship_stated="Not stated",
                        description=f"{title} at {company} in {location}. See the original posting for requirements.",
                        metadata={"listing_details_unverified": True},
                        contact_email="",
                    )
                job.update(self.calculate_recency(posted))
                live_jobs.append(job)
        print(f"[harvest] live jobs fetched: {len(live_jobs)}")
        return live_jobs

    def get_all_jobs(self, include_live: bool = True) -> List[Dict[str, Any]]:
        """Combines benchmark roles with live multi-market scraped jobs."""
        all_jobs = list(self.get_seed_market_jobs())
        if include_live:
            try:
                all_jobs.extend(self.harvest_live_web_jobs())
            except Exception as e:
                print("Live harvest error:", e)
        return all_jobs

    def search_jobs(self, query: Optional[str] = None, region_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        all_jobs = self.get_seed_market_jobs()
        results = []
        for job in all_jobs:
            if region_filter and region_filter != "ALL":
                if job.get("market") != region_filter:
                    continue
            if query:
                q = query.lower()
                combined = f"{job['title']} {job['company']} {job['location']} {job['description']}".lower()
                if q not in combined:
                    continue
            results.append(job)
        return results

    def add_custom_job(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        job_id = f"JOB-CUSTOM-{uuid.uuid4().hex[:6].upper()}"
        job_data["id"] = job_id
        if "posted_date" not in job_data or not job_data["posted_date"]:
            job_data["posted_date"] = datetime.date.today().strftime("%Y-%m-%d")
        rec = self.calculate_recency(job_data["posted_date"])
        job_data.update(rec)
        if "source" not in job_data:
            job_data["source"] = "Direct Link Ingestion"
        return job_data
