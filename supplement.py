"""Official alternate sources and supporting filings."""
from download import fetch
from registry import CHANGE, BONUS

ALT = "https://paytm.com/document/ir/ipo-documents/prospectus.pdf"
NY_Q2 = "https://nsearchives.nseindia.com/corporate/NYKAA_04112026160435_outcome.pdf"
PA_AR = "https://nsearchives.nseindia.com/corporate/PAYTM_28072022213757_SE_Notice_and_Annual_Report.pdf"

if __name__ == "__main__":
    for url in (ALT, NY_Q2, CHANGE, BONUS, PA_AR):
        fetch(url, "pdf")
