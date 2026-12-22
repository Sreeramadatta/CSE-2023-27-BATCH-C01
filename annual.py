"""Find annual reports from the official AGM archive."""
import re
from pathlib import Path
from download import fetch

AGM = "https://ir.paytm.com/AGM"


def reports(row=None):
    row = row or fetch(AGM, "html")
    if row.get("path"):
        html = Path(row["path"]).read_text("utf8").replace(r"\u002F", "/")
        for url in dict.fromkeys(re.findall(r'https://paytm.com/[^"<> ]+?\.pdf', html)):
            if "annual_report" in url.lower():
                yield url


if __name__ == "__main__":
    for url in reports():
        fetch(url, "pdf")
