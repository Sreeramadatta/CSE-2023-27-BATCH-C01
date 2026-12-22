"""Cache official index pages for inspection. Run from repository root."""
from pathlib import Path
import time
import requests

PAGES = {
    "sw": "https://www.swiggy.com/corporate/investor-relations/financial-results/",
    "et": "https://www.eternal.com/investor-relations/results/",
    "pa": "https://ir.paytm.com/",
    "ipo_sw": "https://www.sebi.gov.in/filings/public-issues/nov-2024/swiggy-limited-prospectus_88320.html",
    "ipo_et": "https://www.sebi.gov.in/filings/public-issues/jul-2021/zomato-limited_51289.html",
    "ipo_ny": "https://www.sebi.gov.in/filings/public-issues/nov-2021/fsn-e-commerce-ventures-limited_53828.html",
    "ipo_pa": "https://www.sebi.gov.in/filings/public-issues/nov-2021/one97-communications-limited-prospectus_53936.html",
}
CACHE = Path("data/pages")
if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    for key, url in PAGES.items():
        path = CACHE / key
        if path.exists():
            continue
        time.sleep(1)
        try:
            response = requests.get(url, timeout=15)
            print(key, response.status_code, len(response.content), response.url, flush=True)
            response.raise_for_status()
            path.write_bytes(response.content)
        except requests.RequestException as error:
            print(key, error)
