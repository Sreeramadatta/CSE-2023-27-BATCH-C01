"""Static, offline narrative evidence with no inferred investment outcomes."""
from collections import Counter
from html import escape
from pathlib import Path
from os.path import relpath
from nlp_assets import OUT, LABELS, CATEGORIES

TITLE="AI based stock investment assessment using IPOs and Financial Report analysis"
NAMES={"pa":"Paytm","et":"Eternal","ny":"Nykaa","sw":"Swiggy"}


def pct(v):
    return "—" if v is None else f"{v:.1%}"


def publish(docs,items,chunks,terms,signals,stats):
    byid={r["document_id"]:r for r in docs}
    predictions={}
    for row in chunks:
        predictions.setdefault(row["passage_id"],[]).append(row)
    paytm=[r for r in docs if r["company_id"]=="pa"]
    out=[f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{TITLE}</title>',
    """<style>body{margin:0 auto;max-width:1080px;padding:28px 5%;font:16px/1.55 "Segoe UI",sans-serif;color:#172f46;background:#f7f9fc}
h1{font-size:clamp(25px,4vw,39px);line-height:1.15;max-width:970px}h2{font-size:24px;margin:30px 0 10px}
small,a{color:#155e63}aside,details,article{padding:16px 20px;background:white;border:1px solid #dce4eb;border-radius:8px;margin:12px 0}
aside{border-left:5px solid #08796b}section{overflow:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;background:white;white-space:nowrap}th,td{padding:8px 12px;text-align:right;border-bottom:1px solid #dde5eb}th:first-child,td:first-child{text-align:left}th{background:#193950;color:white}
summary{cursor:pointer;font-weight:600}blockquote{margin:12px 0;border-left:3px solid #acbdcb;padding-left:12px}
.bar{display:flex;border-radius:5px;overflow:hidden;height:18px;margin:6px 0}footer{margin:24px 0}a{overflow-wrap:anywhere}
@media print{article,details,tr{break-inside:avoid}}</style><small>SRIT · C01 / MODULE 3 &nbsp; • &nbsp; FINANCIAL TEXT EVIDENCE</small>""",
    f'<h1>{TITLE}</h1><aside><b>Descriptive research only.</b> Sentiment concerns selected passages and does not constitute a stock investment recommendation. Model probabilities do not measure stock prediction accuracy.</aside>',
    f'<h2>Paytm · narrative review</h2><p>Across the four issuers, {stats["documents_with_text"]} of {stats["eligible_documents"]} eligible filings supplied {stats["passages"]} selected passages on {stats["pages"]} pages. {stats["chunks"]} chunks scored by FinBERT. The inventory contains {stats["inventory"]} PDFs.</p>']
    if not chunks:
        out.append("<aside>FinBERT unavailable. No model sentiment estimates are shown.</aside>")
    colors=["#08786c","#b45029","#617696"]
    out.append("<h2>Paytm · FinBERT label distribution</h2><p>Distinct chunk texts by filing type. The underlying sections differ, so these are not matched changes in company performance.</p>")
    for kind in ("prospectus","quarterly","annual"):
        count=Counter({c["text"]:c["label"] for c in chunks if byid[c["document_id"]] in paytm and byid[c["document_id"]]["document_type"]==kind}.values())
        if not count:continue
        out.append("<article><b>"+kind.title()+"</b> · "+ " / ".join(f"{k} {count[k]}" for k in LABELS))
        out.append('<div class="bar">'+''.join(f'<div style="background:{color};width:{100*count[k]/sum(count.values())}%"></div>' for k,color in zip(LABELS,colors))+'</div></article>')
    out.append('<aside><b>Reading caution</b> · On Paytm prospectus page 38, “may not be able to achieve profitability” is a warning. A word count alone treats able, achieve and profitability as positive. <a href="manual_inspection.csv">View the inspection sample</a>.</aside>')
    out.append("<h2>One row per filing</h2><p>Positive, negative and neutral columns are mean FinBERT probabilities. A dash indicates missing data. Annual reports remain separate from quarterly releases.</p><section><table><tr><th>Issuer · filing</th><th>Period end</th><th>Public date</th><th>Chunks</th><th>Positive</th><th>Negative</th><th>Neutral</th></tr>")
    for d in docs:
        out.append(f'<tr><td>{NAMES[d["company_id"]]} · {d["document_type"]}</td><td>{d["period_end"] or "—"}</td><td>{d["publication_date"] or "—"}</td><td>{d["chunk_count"]}</td>'+''.join(f'<td>{pct(d["mean_"+k])}</td>' for k in LABELS)+'</tr>')
    out.append('</table></section><h2>Language and evidence</h2><p>LM counts use the Loughran–McDonald academic dictionary. Rule hits indicate language frequency only. TF-IDF terms use this demonstration corpus only.</p>')
    for d in docs:
        if not d["passages"]:continue
        ident=d["document_id"]
        name=NAMES[d["company_id"]]
        open_tag=" open" if name=="Paytm" and (d["document_type"]=="prospectus" or d["period_end"]=="2026-09-30") else ""
        out.append(f'<details{open_tag}><summary>{name} · {d["document_type"]} {d["period_end"]} · {d["passages"]} passages</summary>')
        out.append("<p>LM · "+" · ".join(f'{k} {d["lm_"+k]}' for k in CATEGORIES)+f' / {d["lm_tokens"]} words</p>' if not d["missing_dictionary"] else "<p>Dictionary unavailable</p>")
        out.append("<p>TF-IDF · "+", ".join(escape(t["term"])+f' ({t["weight"]:.3f})' for t in terms if t["document_id"]==ident)+"</p>")
        for item in items:
            if item["document_id"]!=ident: continue
            pid=item["passage_id"]
            path=escape(Path(relpath(d["local_file_path"],OUT)).as_posix())
            out.append(f'<a href="{path}#page={item["page"]}">PDF p. {item["page"]}</a> · {item["section"]}<blockquote>{escape(item["text"])}</blockquote>')
            for c in predictions.get(pid,[]):
                out.append('<b>'+c["label"].title()+"</b> · "+" / ".join(k+" "+pct(c[k]) for k in LABELS)+"<br>")
            hits=[s["category"]+" × "+str(s["count"]) for s in signals if s["passage_id"]==pid]
            out.append("<small>"+escape(", ".join(hits) or "No rule match")+"</small><hr>")
        out.append("</details>")
    out.append("""<footer>Small deterministic sample. OCR fallback pages withheld. Section and text-layer errors remain possible. Missing public dates prohibit historical use. No sentiment accuracy study has been completed.
<p><a href="coverage.csv">Coverage</a> · <a href="provenance.csv">Provenance</a> · <a href="validation.json">Validation</a> · <a href="issues.csv">Limitations</a></p>
ProsusAI/finbert · CC BY-NC-SA 4.0 · Loughran–McDonald 1993–2025, University of Notre Dame, academic research.</footer></html>""")
    (OUT/"review.html").write_text("".join(out),encoding="utf8")
