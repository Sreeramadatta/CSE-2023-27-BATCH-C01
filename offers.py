"""Keep RHP and draft evidence separate from final prospectuses."""
import re
from pathlib import Path
from urllib.parse import urljoin
from download import fetch

BASE = "https://www.sebi.gov.in/filings/public-issues/"
OFFERS = {
    ("sw", "drhp"): "sep-2024/swiggy-limited-updated-drhp-i_87047.html",
    ("et", "drhp"): "apr-2021/zomato-limited-drhp_49956.html",
    ("sw", "rhp"): "oct-2024/swiggy-limited-rhp_88045.html",
    ("et", "rhp"): "jul-2021/zomato-limited-rhp_50950.html",
    ("ny", "rhp"): "oct-2021/fsn-e-commerce-ventures-limited-rhp_53384.html",
    ("pa", "rhp"): "oct-2021/one-97-communications-limited_53567.html",
    ("ny", "drhp"): "aug-2021/fsn-e-commerce-ventures-limited_51574.html",
    ("pa", "drhp"): "jul-2021/one-97-communications-limited_51156.html",
}


def link(row):
    text = Path(row["path"]).read_text("utf8")
    match = re.search(r"file=([^'\"]+\.pdf)", text)
    if not match:
        match = re.search(r"file=([^'\"]+\.PDF)", text)
    date = re.search("<h5>(.*?)</h5>", text)
    if match and date:
        return urljoin(BASE, match[1]), date[1]


if __name__ == "__main__":
    for suffix in OFFERS.values():
        row = fetch(BASE + suffix, "html")
        if row.get("path") and (entry := link(row)):
            fetch(entry[0], "pdf")
