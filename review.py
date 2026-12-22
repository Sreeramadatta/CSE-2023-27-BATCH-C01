"""Offline acquisition evidence for the review. No financial features or predictions."""
from html import escape
from pathlib import Path
from os.path import relpath

from acquire import INBOX, M, V
from download import ROOT, attempts, digest
from market import OUT
from registry import PILOT
from sources import TRI
from tables import SCHEMAS, read, write

SCHEMAS["manual_checklist"] = SCHEMAS["missing_documents"]
SCHEMAS["source_log"] = "checked_at url status mime size hash path error"


def checklist():
    gaps = read(V/"missing_documents.csv", "missing_documents").to_dict("records")
    reasons = {"et":"Archive requires interactive selection. Check historical ZOMATO and ETERNAL.",
               "sw":"Investor archive HTTP 403. Use official browser navigation or exchange.",
               "ny":"Investor archive HTTP 403. Exchange PDF timed out."}
    for g in gaps:
        g["reason"] = reasons.get(g["company_id"], g["reason"])
    for key, co in PILOT.items():
        gaps.append(dict(company_id=key, legal_name=co[0], document_type="Daily NSE OHLCV from "+co[4],
                         period_end="2026-12-21", source="NSE website > Market Data > Equity historical security data. Use "+co[1]+" and dated aliases.",
                         expected_filename=co[1]+".csv", destination=str(INBOX.resolve()),
                         priority="P1" if key=="pa" else "P2",
                         reason="Daily series unavailable. Secondary quote service rate limited. Check action basis."))
    gaps.append(dict(legal_name="All four issuers", document_type="NIFTY 500 TRI from 2021-07-23",
                     period_end="2026-12-21", source=TRI+" > Total returns Index Values > NIFTY 500",
                     expected_filename="NIFTY500_TRI.csv", destination=str(INBOX.resolve()),
                     priority="P1", reason="Provider timed out. Verify gross total return series."))
    write(V,"manual_checklist",gaps)
    rows=attempts()
    rows.append(dict(url=PILOT["sw"][5],status=403,error="Archive access forbidden during initial discovery. No retry."))
    write(V,"source_log",rows)


def main():
    checklist()
    coverage = read(V/"dataset_coverage.csv","dataset_coverage")
    docs = read(M/"documents_index.csv","documents_index")
    docs = docs[docs.validation_status=="verified"]
    monthly = read(OUT/"PAYTM_monthly_NSE.csv","monthly")
    page = ROOT/"review.html"
    html = ['''<!doctype html><meta charset="utf-8"><title>AI based stock investment assessment using IPOs and Financial Report analysis</title>
<style>body{margin:3em auto;width:90%;max-width:1000px;color:#172f43;font:16px/1.5 Segoe UI,sans-serif}
table{border-collapse:collapse;width:100%}td,th{padding:6px;text-align:left;border-bottom:1px solid #becfd6}
h2,a{color:#006963}small{color:#485868}svg{width:100%}</style>
<small>SRIT · C01 · 26 December 2026 review · Data check 21 December</small>
<h1>AI based stock investment assessment using IPOs and Financial Report analysis</h1>
<h2>Module 1 · Acquisition evidence</h2>
<p>Preliminary descriptive inventory. No forecast or recommendation. Filing dates and return series remain incomplete.</p>''']
    coverage["company_id"] = coverage.company_id.map({k:v[0] for k,v in PILOT.items()})
    html.append(coverage.rename(columns={"company_id":"Company"}).to_html(index=False,border=0))
    html.append('<p><a href="validation/manual_checklist.csv">Manual checklist</a> · <a href="manifests/documents_index.csv">Full manifest</a> · <a href="manifests/financial_calendar.csv">Quarter calendar</a></p>')
    if len(monthly):
        html.append('<h2>Paytm · NSE monthly trading ranges in INR</h2><p>Each bar connects the reported low and high. November 2021 starts at listing. These are not closing prices or returns.</p><svg viewBox="0 0 960 306">')
        for y in range(0,2001,500):
            h=260-y/8
            html.append(f'<text x="0" y="{h+5}">{y}</text><path d="M55 {h}H955" stroke="#dae3e8"/>')
        for row in monthly.itertuples():
            x = 70+((row.date.year-2021)*12+row.date.month-11)*30
            label = row.date.strftime("%b %Y")
            html.append(f'<path d="M{x} {260-row.low/8}V{260-row.high/8}" stroke="#007870" stroke-width="13"><title>{label} · {row.low} to {row.high}</title></path>')
            if (x-70)%120 == 0:
                html.append(f'<text x="{x-26}" y="290">{label}</text>')
        html.append('</svg><p>Source · Paytm FY22, FY23 and FY24 annual reports, PDF pages 61, 99 and 89. <a href="market/PAYTM_monthly_NSE.csv">Source rows</a></p>')
    html.append('<h2>Validated local documents</h2><p>Alternate copies of the same prospectus count once in coverage. Open the original locally or follow the source.</p><table><tr><th>Issuer</th><th>Type</th><th>Period</th><th>Pages</th><th>SHA-256 prefix</th></tr>')
    for d in docs.itertuples():
        path=Path(d.local_file_path)
        if digest(path.read_bytes()) != d.file_hash:
            raise ValueError("Evidence changed")
        href=escape(Path(relpath(path, ROOT)).as_posix())
        date="" if str(d.period_end)=="NaT" else d.period_end.date()
        html.append(f'<tr><td>{PILOT[d.company_id][1]}</td><td><a href="{href}">{d.document_type}</a></td><td>{date}</td><td>{d.pages}</td><td><a href="{escape(d.source_page_url)}">{d.file_hash[:12]}</a></td></tr>')
    page.write_text("".join(html)+"</table>",encoding="utf8")


if __name__=="__main__":
    main()
