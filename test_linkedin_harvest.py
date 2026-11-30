import urllib.request
import urllib.parse
from bs4 import BeautifulSoup

searches = [
    ('INDIA', 'Plant Head chemical', 'India'),
    ('INDIA', 'VP Operations chemical', 'India'),
    ('WESTERN', 'Operations Manager chemical', 'Ireland'),
    ('WESTERN', 'Production Manager chemical polymer', 'United Kingdom'),
    ('EAST_AFRICA', 'Operations Director chemical', 'Kenya'),
    ('EAST_AFRICA', 'Plant Manager manufacturing', 'Tanzania'),
    ('ASIA', 'Manufacturing Operations Manager chemical', 'Singapore'),
    ('ASIA', 'Plant General Manager chemical', 'Vietnam')
]

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'}

total_found = 0
for market, kw, loc in searches:
    q = urllib.parse.quote_plus(kw)
    l = urllib.parse.quote_plus(loc)
    url = f'https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={q}&location={l}&start=0'
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as r:
            soup = BeautifulSoup(r.read().decode('utf-8', errors='ignore'), 'html.parser')
            cards = soup.find_all('li')
            print(f'[{market}] "{kw}" in {loc}: Found {len(cards)} live postings')
            total_found += len(cards)
            for c in cards[:2]:
                title = c.find('h3', class_='base-search-card__title')
                comp = c.find('h4', class_='base-search-card__subtitle')
                if title and comp:
                    print('   ->', title.get_text(strip=True), 'at', comp.get_text(strip=True))
    except Exception as e:
        print(f'[{market}] Error: {e}')

print(f'\nTOTAL LIVE LINKEDIN JOBS HARVESTED: {total_found}')
