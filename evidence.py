"""Publish only visually checked values in the offline Paytm demonstration."""
from collections import defaultdict
from decimal import Decimal
from html import escape
from pathlib import Path
from os.path import relpath
import json
import csv

from pdf_pages import OUT

INCOME = ("revenue_operations","other_income","total_income")


def validate_sample(rows):
    groups = defaultdict(dict)
    for r in rows:
        key=(r["document_id"],r["scope"],r["period_end"],r["duration"])
        if r["metric"] in groups[key]:
            raise ValueError("Ambiguous reviewed duplicate")
        groups[key][r["metric"]]=Decimal(r["normalized_value"])
    counts=defaultdict(int)
    for values in groups.values():
        for a,b,c in [INCOME,("equity","liabilities","assets")]:
            if {a,b,c} <= values.keys():
                if values[a]+values[b]!=values[c]:
                    raise ValueError("Review source reconciliation for "+c)
                counts[c]+=1
    return dict(counts)


def source(row):
    link = Path(relpath(row["local_file_path"], OUT)).as_posix()
    return f'<a href="{escape(link)}#page={row["page"]}">PDF p. {row["page"]}</a>'


def publish(verified,coverage,summary):
    with (OUT/"ipo_disclosures.csv").open(encoding="utf-8-sig") as f:
        tagged={(r["file_hash"],r["page"],r["section"]):r for r in csv.DictReader(f)}
    with open("disclosure_checks.csv",encoding="utf-8-sig") as f:
        samples=list(csv.DictReader(f))
    checked=[(r,tagged.get((r["file_hash"],r["page"],r["section"]))) for r in samples]
    summary["disclosure_spot_checks"]={"found":sum(bool(row) for _,row in checked),"reviewed":len(samples)}
    summary["checked_reconciliations"]=validate_sample(verified)
    (OUT/"validation.json").write_text(json.dumps(summary,indent=2),"utf8")
    rows = [x for x in verified if x["company_id"]=="pa" and x["scope"]=="consolidated"]
    quarterly=[r for r in rows if r["document_type"]=="quarterly"]
    latest=max(r["period_end"] for r in quarterly)
    sample=[r for r in quarterly if r["period_end"]==latest]
    html=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>AI based stock investment assessment using IPOs and Financial Report analysis</title>
<style>body{font:16px/1.45 'Segoe UI',sans-serif;color:#16324a;margin:4% auto;max-width:960px;padding:0 18px}
h1{line-height:1.16}h2{margin-top:30px}small,a{color:#03675c}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{padding:7px;border-bottom:1px solid #ccd9dc;text-align:right}td:first-child,th:first-child{text-align:left}
th{background:#113653;color:white}aside{background:#eef7f5;padding:14px}section{overflow:auto}
@media print{tr{break-inside:avoid}h2{break-after:avoid}}</style>
<small>SRIT · C01 · MODULE 2 / EXTRACTION EVIDENCE</small>
<h1>AI based stock investment assessment using IPOs and Financial Report analysis</h1>
<h2>One 97 Communications Limited · Paytm</h2>
<aside>Consolidated figures visually checked against original pages. Descriptive evidence only.
No prediction or investment recommendation. Missing publication timestamps block historical use.</aside>''']
    html.append(f'<p>{summary["documents"]} PDFs across four companies · {summary["pages"]:,} pages · {len(rows)} visually checked Paytm values</p>')
    for duration,title in [("quarter","Quarter ended"),("as_at","Balance sheet at"),("half_year","Cash flows for six months ended")]:
        subset=[r for r in sample if r["duration"]==duration]
        if not subset:
            continue
        html.append(f'<h2>{title} {latest}</h2><section><table><tr><th>Metric</th><th>Printed</th><th>Unit</th><th>Normalized INR¹</th><th>Source</th></tr>')
        for r in subset:
            label=r["metric"].replace("_"," ").replace("eps","EPS").capitalize().replace("Eps","EPS")
            unit="INR/share" if r["metric"].startswith("eps") else r["original_unit"]
            html.append(f'<tr><td>{label}</td><td>{escape(r["original_value"])}</td><td>{unit}</td><td>{Decimal(r["normalized_value"]):,}</td><td>{source(r)}</td></tr>')
        html.append("</table></section>")
    html.append('<small>¹ EPS remains INR per share. Parentheses denote negatives. Each balance is a point-in-time amount.</small>')
    history=sorted([r for r in quarterly if r["metric"]=="revenue_operations"],key=lambda r:r["period_end"])
    peak=max(Decimal(r["normalized_value"]) for r in history)
    html.append('<h2>Quarterly revenue from operations</h2><p>Reported amounts converted to INR crore for comparison.</p><section><table><tr><th>Quarter end</th><th>Original</th><th>INR crore</th><th>Relative to peak</th><th>Evidence</th></tr>')
    for r in history:
        v=Decimal(r["normalized_value"])
        html.append(f'<tr><td>{r["period_end"]}</td><td>{r["original_value"]} {r["original_unit"]}</td><td>{v/10000000:,.1f}</td><td><div style="height:10px;background:#007c72;width:{100*v/peak:.1f}%"></div></td><td>{source(r)}</td></tr>')
    html.append('</table></section><h2>Other reporting contexts</h2>')
    for r in rows:
        if r["document_type"]!="quarterly" and r["metric"]=="revenue_operations":
            html.append(f'<p>{r["period_role"].title()} · {r["document_type"]} · {r["duration"]} ended {r["period_end"]} · Revenue from operations INR {r["original_value"]} {r["original_unit"]} · {source(r)}</p>')
    html.append("<h2>IPO disclosure evidence</h2>")
    for item,row in checked:
        if row and row["company_id"]=="pa":
            html.append(f'<p>{source(row)} · {escape(item["review_note"])}</p>')
    html.append('<h2>Evidence files</h2><a href="verified_metrics.csv">Checked values</a> · <a href="coverage.csv">Coverage</a> · <a href="issues.csv">Review queue</a> · <a href="ipo_disclosures.csv">IPO index</a> · <a href="validation.json">Checks</a></html>')
    (OUT/"review.html").write_text("".join(html),"utf8")
    (OUT/"paytm_sample.md").write_text("# Paytm consolidated financial evidence\n\nDescriptive sample. No predictions.\n\n"+
        "\n".join(f"- {r['period_end']} · {r['duration']} · {r['metric']} {r['original_value']} {r['original_unit']} · {source(r)}" for r in sample),"utf8")
