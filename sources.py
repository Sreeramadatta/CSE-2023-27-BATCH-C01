"""Supplementary source discovery and unadjusted quote candidates."""
from download import fetch, prospectus

NY = "https://www.nykaa.com/investor-relations/lp"
TRI = "https://www.niftyindices.com/reports"
IX = [
    "https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_209499_04112026173603_iXBRL_WEB.html",
    "https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_204544_26102026225229_iXBRL_WEB.html",
    "https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_156482_09052026120912_iXBRL_WEB.html",
    "https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_GOVERNANCE_151044_16042026170222_iXBRL_WEB.html",
    "https://nsearchives.nseindia.com/corporate/ixbrl/INTEGRATED_FILING_INDAS_203208_22102026184114_iXBRL_WEB.html"
]
QUOTES = {symbol: f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.NS?range=10y&interval=1d&events=div%2Csplits"
          for symbol in ("PAYTM", "NYKAA", "ETERNAL", "SWIGGY")}

if __name__ == "__main__":
    for url in (NY, TRI, *IX):
        fetch(url, "html")
    for url in QUOTES.values():
        if fetch(url, "json").get("status") in (401, 403, 429):
            break
    for code in ("pa", "sw"):
        row = fetch(prospectus(code), "pdf")
        if "IncompleteRead" in row.get("error", ""):
            fetch(prospectus(code), "pdf", refresh=True)
