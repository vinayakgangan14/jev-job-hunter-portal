"""
JEV System-One Fast Decision Engine for Vinayak Gangan's Global Job Portal.
Implements Jev decision primitives:
- Noul: Boolean evaluation with calibrated confidence scores (e.g. True/False for salary >= 70L, visa sponsorship, target region, freshness <= 9d)
- Score: Multi-dimensional fit score (0-100)
- Choice: Categorical routing decision (APPLY_HIGH_PRIORITY_AUTOPILOT, APPLY_STANDARD, REJECT)
"""

import re
import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class NoulResult:
    """Jev Noul primitive: Boolean outcome with calibrated confidence."""
    value: bool
    confidence: float
    rationale: str

@dataclass
class JevEvaluation:
    job_id: str
    target_market: str
    is_target_region: NoulResult
    is_domain_match: NoulResult
    is_salary_eligible: NoulResult
    is_sponsorship_eligible: NoulResult
    is_fresh_posting: NoulResult
    fit_score: float  # Jev Score primitive (0-100)
    decision: str     # Jev Choice primitive
    rejection_reasons: List[str]
    qualification_highlights: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "job_id": self.job_id,
            "target_market": self.target_market,
            "is_target_region": asdict(self.is_target_region),
            "is_domain_match": asdict(self.is_domain_match),
            "is_salary_eligible": asdict(self.is_salary_eligible),
            "is_sponsorship_eligible": asdict(self.is_sponsorship_eligible),
            "is_fresh_posting": asdict(self.is_fresh_posting),
            "fit_score": round(self.fit_score, 1),
            "decision": self.decision,
            "rejection_reasons": self.rejection_reasons,
            "qualification_highlights": self.qualification_highlights
        }

class JevDecisionEngine:
    def __init__(self, profile_path: Optional[str] = None):
        self.candidate_name = "Vinayak Gangan"
        self.current_location = "Nigeria"
        self.citizenship = "Indian"
        
        # Strict chemical / adhesives / resins / polymers / construction-chemical domain keywords.
        # Generic words like "manufacturing" or "operations manager" alone no longer pass the domain gate.
        self.core_product_keywords = [
            "adhesive", "contact adhesive", "glue", "white glue", "paper glue", "pvc glue",
            "craft glue", "casein", "casine", "acrylic glue", "acrylic-based", "sealant",
            "resin", "alkyd", "acrylic", "polyester", "polyurethane", "amino resin",
            "solvent-based", "water-based", "polymer", "co-polymer", "copolymer", "styrene",
            "pva", "pvac", "pvoh", "emulsion", "latex", "epoxy", "binder",
            "paint", "coating", "coatings", "lubricant", "lubricating", "grease", "base oil", "lube",
            "construction chemical", "admixture", "concrete admixture", "grinding aid",
            "cementitious", "cementecious", "tile adhesive", "grout", "waterproofing", "water proofing",
            "ts101", "ts 101", "elastomer",
            "plastic", "plastics", "blow mould", "blow mold", "injection blow",
            "injection mould", "injection mold", "extrusion blow", "hdpe",
        ]
        self.chemical_sector_keywords = [
            "chemical", "specialty chemical", "speciality chemical", "petrochemical",
            "process plant", "batch reactor", "formulation", "compounding", "reactor",
        ]
        self.known_chemical_employers = [
            "basf", "henkel", "sika", "fosroc", "pidilite", "bostik", "h.b. fuller", "hb fuller",
            "akzonobel", "ppg", "sherwin", "jotun", "asian paints", "berger", "kansai", "nerolac",
            "mapei", "ardex", "saint-gobain", "dow", "arkema", "evonik", "clariant", "huntsman",
            "wacker", "covestro", "sabic", "lyondell", "indorama", "quaker houghton",
            "navin fluorine", "srf", "atul", "deepak nitrite", "aarti industries", "upl",
            "tata chemicals", "gujarat fluorochemicals", "crown paints", "sadolin", "plascon",
            "purechem", "kronospan", "unilin", "allnex", "synthomer", "celanese", "solvay",
            "insignia", "coral paints", "duracoat", "basco", "galaxy paints", "twiga chemical",
            "orbit chemical", "indigo paints", "shalimar paints", "chryso", "laticrete", "weber",
            "castrol", "fuchs", "valvoline", "kluber", "gulf oil", "petronas", "totalenergies",
            "exxonmobil", "mobil", "shell", "inventys",
        ]
        self.domain_keywords = self.core_product_keywords + self.chemical_sector_keywords

        self.east_africa_countries = ["kenya", "tanzania", "uganda", "rwanda", "ethiopia"]
        self.western_countries = ["ireland", "united kingdom", "uk", "germany", "netherlands", "france", "usa", "united states", "canada", "europe", "switzerland", "sweden", "austria", "denmark", "norway", "croatia", "new york",
                                  "copenhagen", "oslo", "zagreb", "dublin"]
        self.asian_targets = ["singapore", "vietnam", "malaysia", "thailand", "asia", "united arab emirates", "saudi arabia"]

    def evaluate_target_region(self, location_str: str) -> tuple[NoulResult, str]:
        loc = (location_str or "").lower()
        if "india" in loc or any(city in loc for city in ["mumbai", "pune", "delhi", "gurugram", "noida", "bengaluru", "bangalore", "hyderabad", "chennai", "gujarat", "ahmedabad", "vadodara", "vapi", "dahej", "hazira"]):
            return NoulResult(value=True, confidence=0.99, rationale="Recognized as India market."), "INDIA"
            
        if any(re.search(rf"\b{re.escape(w)}\b", loc) for w in self.western_countries):
            matched = next(w for w in self.western_countries if re.search(rf"\b{re.escape(w)}\b", loc))
            return NoulResult(value=True, confidence=0.96, rationale=f"Recognized as Western/European market ({matched.title()})."), "WESTERN"
            
        if any(city in loc for city in ("nairobi", "mombasa", "dar es salaam", "arusha")):
            return NoulResult(value=True, confidence=0.98, rationale="Recognized as Kenya or Tanzania."), "EAST_AFRICA"

        if any(ea in loc for ea in self.east_africa_countries):
            matched = next(ea for ea in self.east_africa_countries if ea in loc)
            return NoulResult(value=True, confidence=0.98, rationale=f"Matches preferred East Africa region ({matched.title()})."), "EAST_AFRICA"
            
        if "africa" in loc or any(af in loc for af in ["nigeria", "ghana", "sub-saharan"]):
            return NoulResult(value=True, confidence=0.88, rationale="Recognized as Africa continent market."), "AFRICA_GENERAL"
            
        if any(re.search(rf"\b{re.escape(asia)}\b", loc) for asia in self.asian_targets):
            matched = next(asia for asia in self.asian_targets if re.search(rf"\b{re.escape(asia)}\b", loc))
            return NoulResult(value=True, confidence=0.95, rationale=f"Matches Asian target market ({matched.title()})."), "ASIA"
            
        return NoulResult(value=False, confidence=0.85, rationale=f"Location '{location_str}' does not match target search markets."), "UNKNOWN"

    def evaluate_freshness(self, days_ago: int) -> NoulResult:
        """Noul primitive: Evaluates if job is within the critical 0-9 days window."""
        if days_ago <= 4:
            return NoulResult(value=True, confidence=0.99, rationale=f"Posted {days_ago} days ago (Prime Fresh window). High probability of active consideration.")
        elif days_ago <= 9:
            return NoulResult(value=True, confidence=0.92, rationale=f"Posted {days_ago} days ago (Active recruiting window).")
        else:
            return NoulResult(value=False, confidence=0.95, rationale=f"Posted {days_ago} days ago (Stale/Expired). High risk of already finalized shortlists.")

    def evaluate_salary_india(self, salary_str: str, title: str, description: str) -> NoulResult:
        combined = f"{salary_str} {title} {description}".lower()
        crore_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:cr|crore)', combined)
        if crore_match:
            cr_val = float(crore_match.group(1))
            if cr_val >= 0.7:
                return NoulResult(value=True, confidence=0.98, rationale=f"Explicit executive compensation of {cr_val} Crore (>= 70 Lakhs INR).")
            else:
                return NoulResult(value=False, confidence=0.98, rationale=f"Compensation of {cr_val} Crore is below required 70 Lakhs threshold.")

        lakh_matches = re.findall(r'(\d+(?:\.\d+)?)\s*(?:-|to)?\s*(\d+(?:\.\d+)?)?\s*(?:lakh|lac|lpa|l\b)', combined)
        if lakh_matches:
            found_vals = []
            for m in lakh_matches:
                for num in m:
                    if num:
                        try:
                            found_vals.append(float(num))
                        except ValueError:
                            pass
            if found_vals:
                max_val = max(found_vals)
                if max_val >= 70.0:
                    return NoulResult(value=True, confidence=0.95, rationale=f"Explicit salary up to {max_val} Lakhs meets >= 70 LPA requirement.")
                else:
                    return NoulResult(value=False, confidence=0.97, rationale=f"Stated salary range maximum ({max_val} Lakhs) is BELOW mandatory 70 Lakhs limit.")

        senior_roles = ["vice president", "vp operations", "director of manufacturing", "country head", "chief operating officer", "president manufacturing", "general manager - plant", "head - operations"]
        if any(sr in title.lower() for sr in senior_roles):
            return NoulResult(value=True, confidence=0.82, rationale="Undisclosed salary, but executive seniority maps to 70L - 1.5 Cr band.")
            
        return NoulResult(value=False, confidence=0.90, rationale="No verification of > 70 Lakhs INR compensation found for Indian market.")

    def evaluate_sponsorship(self, market: str, description: str, raw_meta: Dict[str, Any]) -> NoulResult:
        text = f"{description} {json.dumps(raw_meta)}".lower()
        no_sponsor_patterns = [
            "no visa sponsorship", "must be legally authorized without sponsorship",
            "sponsorship is not available", "unable to sponsor", "cannot sponsor",
            "must have existing right to work", "no permit support", "eu/uk citizens only",
            "must be us citizen or green card holder"
        ]
        if any(p in text for p in no_sponsor_patterns):
            return NoulResult(value=False, confidence=0.99, rationale="Job explicitly states NO visa sponsorship.")
            
        sponsor_patterns = [
            "visa sponsorship available", "sponsorship provided", "relocation assistance provided",
            "international applicants welcome", "critical skills employment permit",
            "tier 2 sponsorship", "skilled worker visa sponsorship", "visa support",
            "expat package", "relocation package", "lmia", "employment pass"
        ]
        if any(p in text for p in sponsor_patterns):
            return NoulResult(value=True, confidence=0.97, rationale="Job explicitly offers visa sponsorship or relocation permit.")

        if market in ["WESTERN", "ASIA"]:
            if any(term in text for term in ["multinational", "global", "relocation", "international", "donegal", "pharma", "chemical"]):
                return NoulResult(value=True, confidence=0.75, rationale="Eligible critical skills occupation in target geography.")
            return NoulResult(value=False, confidence=0.70, rationale="Western/Asian position does not confirm visa sponsorship.")

        if market in ["EAST_AFRICA", "AFRICA_GENERAL"]:
            return NoulResult(value=True, confidence=0.92, rationale="African leadership / expat roles typically sponsor work permits.")

        return NoulResult(value=True, confidence=0.85, rationale="Sponsorship criteria satisfied.")

    def evaluate_domain_and_fit(self, title: str, description: str, market: str, location: str = "", company: str = "") -> tuple[NoulResult, float, List[str]]:
        text = f"{title} {company} {description}".lower()
        title_l = title.lower()
        company_l = (company or "").lower()

        core_matches = [kw for kw in self.core_product_keywords if kw in text]
        chem_matches = [kw for kw in self.chemical_sector_keywords if kw in text]
        employer_matches = [emp for emp in self.known_chemical_employers if emp in company_l]
        matches = core_matches + chem_matches + employer_matches

        domain_match = NoulResult(
            value=len(matches) >= 1,
            confidence=min(0.99, 0.65 + 0.08 * len(matches)) if matches else 0.90,
            rationale=(
                f"Matched chemical/product expertise: {', '.join(matches[:5])}"
                if matches
                else "No chemical, adhesive, resin, polymer, coatings, or construction-chemical domain match detected."
            )
        )

        score = 30.0
        highlights = []

        # 1. Production & Plant Leadership
        if any(t in title_l for t in [
            "plant head", "plant manager", "production head", "production manager",
            "manufacturing head", "head of manufacturing", "operations manager",
            "head of operations", "operations director", "production director",
            "works manager", "site head", "site manager", "factory manager",
            "unit head", "vp operations", "vp manufacturing", "general manager",
        ]):
            score += 22.0
            highlights.append("Direct plant / production leadership alignment")

        # 2. Core Chemical Industry Expertise (Adhesives, Resins, Polymers, Construction Chemicals, Coatings)
        if core_matches:
            score += 28.0
            highlights.append(f"Core product match: {', '.join(core_matches[:4])}")
        elif chem_matches or employer_matches:
            score += 18.0
            highlights.append(f"Chemical sector match: {', '.join((chem_matches + employer_matches)[:3])}")
        else:
            score -= 15.0

        # 3. Quality & Compliance (IATF, ISO, 5S, RCA, SPC)
        if any(q in text for q in ["iatf", "iso 9001", "iso 14001", "iso 45001", "iso", "audit", "5s", "rca", "root cause", "spc", "quality control"]):
            score += 7.0
            highlights.append("Quality & compliance match (IATF / ISO / 5S / RCA / SPC)")

        # 4. Automation, Systems & Data/OEE (PLC/SCADA/DCS, SAP/ERP/Navision, OEE, Batch Cycle, Preventive Maint.)
        if any(opt in text for opt in [
            "oee", "cycle time", "batch", "yield", "downtime", "preventive maintenance",
            "capacity planning", "lean", "six sigma", "continuous improvement",
            "emerson", "plc", "scada", "dcs", "yokogawa", "sap", "erp", "navision", "python", "sql", "ims",
        ]):
            score += 7.0
            highlights.append("Process optimization, OEE & automation/ERP match (PLC/SCADA/DCS, SAP/Navision)")

        # 5. Project Management & Commissioning (Erection, P&ID, FAT, Capex)
        if any(pm in text for pm in [
            "commissioning", "erection", "p&id", "capex", "greenfield", "brownfield",
            "factory acceptance", "hydro testing", "pneumatic", "installation",
        ]):
            score += 5.0
            highlights.append("Project management & plant commissioning match (Capex, P&ID, FAT)")

        # 6. Target Relocation Destination bonus
        if any(place in location.lower() for place in (
            "ireland", "dublin", "denmark", "copenhagen", "norway", "oslo", "croatia", "zagreb", "new york",
            "kenya", "nairobi", "tanzania", "dar es salaam",
        )):
            score += 5.0
            highlights.append("Matches a priority relocation destination")

        score = min(98.0, max(15.0, score))
        return domain_match, score, highlights

    def evaluate_job(self, job: Dict[str, Any]) -> JevEvaluation:
        job_id = str(job.get("id", "job_0"))
        title = job.get("title", "")
        location = job.get("location", "")
        salary = job.get("salary", "")
        description = job.get("description", "")
        days_ago = job.get("days_ago", 2)
        raw_meta = job.get("metadata", {})

        # Step 1: Target Region Noul
        region_noul, market = self.evaluate_target_region(location)
        unverified_listing = (
            job.get("source") == "LinkedIn Live Harvester"
            and raw_meta.get("listing_details_unverified", False)
        )
        if unverified_listing and not region_noul.value and job.get("market") in {
            "WESTERN", "ASIA", "AFRICA_GENERAL", "EAST_AFRICA"
        }:
            market = job["market"]
            region_noul = NoulResult(value=True, confidence=0.75, rationale="Found within a target region search.")
        
        # Step 2: Freshness Noul (Must be <= 9 days)
        freshness_noul = self.evaluate_freshness(days_ago)

        # Step 3: Domain Match & Fit Score
        company = job.get("company", "")
        domain_noul, fit_score, highlights = self.evaluate_domain_and_fit(title, description, market, location, company)

        # Step 4: Market Specific Gating
        rejection_reasons = []

        if not freshness_noul.value:
            rejection_reasons.append(f"Posting Stale/Expired: {freshness_noul.rationale}")

        if not region_noul.value:
            rejection_reasons.append(f"Region filter failed: {region_noul.rationale}")

        if not domain_noul.value:
            rejection_reasons.append(f"Domain mismatch: {domain_noul.rationale}")

        if market == "INDIA":
            salary_noul = self.evaluate_salary_india(salary, title, description)
            if not salary_noul.value:
                rejection_reasons.append(f"India Salary requirement failed: {salary_noul.rationale}")
        else:
            salary_noul = NoulResult(value=True, confidence=0.90, rationale="Salary check non-gating for non-Indian markets.")

        requires_permit_review = unverified_listing and market != "INDIA"
        if requires_permit_review:
            sponsorship_noul = NoulResult(value=False, confidence=0.95, rationale="Check work permit support in the original listing.")
        elif market in ["WESTERN", "ASIA"]:
            sponsorship_noul = self.evaluate_sponsorship(market, description, raw_meta)
            if not sponsorship_noul.value:
                rejection_reasons.append(f"Visa sponsorship requirement failed: {sponsorship_noul.rationale}")
        else:
            sponsorship_noul = NoulResult(value=True, confidence=0.95, rationale=f"Visa sponsorship satisfied for {market}.")

        # Step 5: Choice Primitive (Routing)
        if rejection_reasons:
            if any("stale" in r.lower() for r in rejection_reasons):
                decision = "REJECT_STALE_JOB"
            elif any("salary" in r.lower() for r in rejection_reasons):
                decision = "REJECT_SALARY_BELOW_70L"
            elif any("sponsorship" in r.lower() for r in rejection_reasons):
                decision = "REJECT_NO_SPONSOR"
            else:
                decision = "REJECT_CRITERIA_UNMET"
        else:
            if requires_permit_review:
                decision = "MANUAL_REVIEW"
            elif fit_score >= 70.0 and freshness_noul.value:
                decision = "APPLY_HIGH_PRIORITY_AUTOPILOT"
            elif fit_score >= 60.0:
                decision = "APPLY_STANDARD"
            else:
                decision = "MANUAL_REVIEW"

        return JevEvaluation(
            job_id=job_id,
            target_market=market,
            is_target_region=region_noul,
            is_domain_match=domain_noul,
            is_salary_eligible=salary_noul,
            is_sponsorship_eligible=sponsorship_noul,
            is_fresh_posting=freshness_noul,
            fit_score=fit_score,
            decision=decision,
            rejection_reasons=rejection_reasons,
            qualification_highlights=highlights
        )
