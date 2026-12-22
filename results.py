"""Select results posted in the Paytm investor archive."""
from html import unescape
import re
from pathlib import Path
from download import fetch

PAYTM = "https://ir.paytm.com/financial-results"


def links(page=None):
    page = page or fetch(PAYTM, "html")
    if not page.get("path"):
        return []
    text = unescape(Path(page["path"]).read_text("utf8").replace(r"\u002F", "/"))
    urls = dict.fromkeys(re.findall(r'https://paytm.com/[^"<> ]+?\.pdf', text))
    return [u for u in urls if re.search("result|financial", u.split("/")[-1], re.I)
            and "Q2_FY2022" not in u]


if __name__ == "__main__":
    for url in links():
        fetch(url, "pdf")
