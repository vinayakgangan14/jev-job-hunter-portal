import urllib.request
import urllib.parse
import re
from bs4 import BeautifulSoup

def search_live_jobs(query, market_tag, max_results=5):
    encoded = urllib.parse.quote_plus(query)
    url = f"https://html.duckduckgo.com/html/?q={encoded}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    )
    
    jobs = []
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
            soup = BeautifulSoup(html, "html.parser")
            
            results = soup.find_all("div", class_="result")
            for r in results:
                title_el = r.find("a", class_="result__snippet")
                link_el = r.find("a", class_="result__url")
                header_el = r.find("a", class_="result__title")
                
                if not header_el:
                    continue
                    
                raw_title = header_el.get_text(strip=True)
                raw_snippet = title_el.get_text(strip=True) if title_el else ""
                raw_link = header_el.get("href", "")
                
                # Filter for genuine job relevance
                combined = f"{raw_title} {raw_snippet}".lower()
                if not any(k in combined for k in ["manager", "head", "director", "lead", "operations", "production"]):
                    continue
                if not any(d in combined for d in ["chemical", "polymer", "resin", "adhesive", "manufacturing", "plant", "materials"]):
                    continue
                
                # Extract potential company name
                company = "Executive Search / Employer"
                if " at " in raw_title:
                    company = raw_title.split(" at ")[-1].split(" - ")[0].split(" | ")[0].strip()
                elif " - " in raw_title:
                    parts = raw_title.split(" - ")
                    if len(parts) > 1:
                        company = parts[1].strip()
                        
                jobs.append({
                    "title": raw_title[:80],
                    "company": company[:50],
                    "description": raw_snippet,
                    "url": raw_link,
                    "market": market_tag
                })
                if len(jobs) >= max_results:
                    break
    except Exception as e:
        print(f"Error querying '{query}': {e}")
        
    return jobs

print("Testing live search for Ireland & Western jobs...")
res_ie = search_live_jobs('site:linkedin.com/jobs ("Production Manager" OR "Operations Manager") "chemical" Ireland', "WESTERN", 3)
print(f"Found {len(res_ie)} Ireland jobs:")
for j in res_ie:
    print(" -", j["title"], "| Company:", j["company"])

print("\nTesting live search for India >70L / Executive jobs...")
res_in = search_live_jobs('site:linkedin.com/jobs ("VP Operations" OR "Plant Head") chemical India', "INDIA", 3)
print(f"Found {len(res_in)} India jobs:")
for j in res_in:
    print(" -", j["title"], "| Company:", j["company"])

print("\nTesting live search for East Africa...")
res_ea = search_live_jobs('site:linkedin.com/jobs ("Plant Manager" OR "Operations") chemical Kenya OR Tanzania', "EAST_AFRICA", 3)
print(f"Found {len(res_ea)} East Africa jobs:")
for j in res_ea:
    print(" -", j["title"], "| Company:", j["company"])
