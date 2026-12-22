"""Offline HTML with accessible numerical labels, local PDF links and no JavaScript."""
from html import escape

TITLE = 'AI based stock investment assessment using IPOs and Financial Report analysis'


def fmt(x):
    return '—' if x is None else f'{x:,.2f}'


def link(r, prefix=''):
    path = r[prefix+'local_file_path']
    if not path:
        return '—'
    p = r[prefix+'page']
    return f'<a href="../../{escape(path)}#page={p}">p. {p}</a>'


def table(head, rows):
    return ('<div class="scroll"><table><thead><tr>'+''.join(f'<th>{s}</th>' for s in head)+
            '</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>'
                                         for row in rows)+'</tbody></table></div>')


def bar(label, value, maximum, text):
    width = 100*value/maximum
    return (f'<div class="bar"><span>{escape(label)}</span><div class="track">'
            f'<div style="width:{width:.3f}%"></div></div><b>{escape(text)}</b></div>')


def render(out, data):
    pa = [r for r in data['comparisons'] if r['company_id']=='pa']
    season = [r for r in pa if r['indicator']=='Same-season revenue']
    totals = [r for r in data['proceeds'] if r['object_code']=='T']
    latest = totals[-1]
    notes = data['supporting_evidence']
    parts = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{TITLE}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f4f6f4;color:#173342;font:16px/1.55 system-ui}}
main{{max-width:1080px;margin:auto;padding:2vw}}header,section{{padding:clamp(16px,3vw,36px);border-radius:14px;margin:16px 0;background:white}}
header{{background:#103745;color:white}}h1{{font-size:clamp(26px,4vw,42px);line-height:1.1}}h2{{margin-top:0}}
a{{color:#00675f}}header a{{color:#a2f1d9}}.scroll{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
td,th{{padding:10px;border-bottom:1px solid #dae3e4;text-align:left}}th{{background:#edf5f2}}
.bar{{display:grid;grid-template-columns:100px 1fr minmax(90px,auto);align-items:center;gap:12px;margin:12px 0}}
.track,.track div{{height:15px;background:#e5eeec;border-radius:4px}}.track div{{background:#09796c}}
aside{{background:#fff3d8;padding:15px;border-left:4px solid #c68a26}}summary{{cursor:pointer;font-weight:600}}
details{{margin:14px 0}}blockquote{{margin:12px;padding-left:14px;border-left:3px solid #95b8b7}}
@media print{{body{{background:white}}section,tr,.bar{{break-inside:avoid}}.scroll{{overflow:visible}}}}
</style><main><header><small>{TITLE}</small><h1>Paytm · From prospectus to reported results</h1>
<p>One 97 Communications Limited · Cover {pa[0]['ipo_cover_date']} {link(notes['cover'])} · Recorded publication {pa[0]['ipo_publication_date']} · Last period {latest['period_end']}</p>
<a href="#finance">Financials</a> · <a href="#funds">Proceeds</a> · <a href="#language">Disclosure review</a> · <a href="#audit">Evidence</a></header>
<aside>Retrospective study. Reporting periods are distinct from publication dates. No causal claims, forecasts or investment recommendations. Page links open the original local PDFs.</aside>
<section id="finance"><h2>Consolidated financial results</h2>
<p>Restated year ended March 2021 and reported year ended March 2026. Currency in ₹ crore. Changes in percentages are percentage points.</p>"""]
    parts.append(table(['Indicator','FY21','FY26','Change','IPO','Annual'],
                       [[escape(r['indicator'])+' ('+r['unit']+')',fmt(r['baseline']),fmt(r['observation']),
                         fmt(r['change']),link(r,'ipo_'),link(r,'actual_')] for r in pa[:7]]))
    parts.append("""<p>Annual growth compares each year with its own prior year. A loss becoming a profit is shown in rupees.
The borrowings dash remains unresolved and a common operating margin definition is unavailable.</p></section>""")
    if season:
        points = [('2021 · IPO',season[0]['baseline'])]+[(r['actual_period_end'][:4],r['observation']) for r in season]
        parts.append('<section><h2>June-quarter revenue · ₹ crore</h2><p>Same season, three months per observation. The first value is pre-listing.</p>')
        scale = max(y for _,y in points)
        parts.extend(bar(x,y,scale,fmt(y)) for x,y in points)
        parts.append('<p>Source pages · '+link(season[0],'ipo_')+' · '+' · '.join(
            r['actual_period_end'][:4]+' '+link(r,'actual_') for r in season)+'</p></section>')
    parts.append(f"""<section id="funds"><h2>How much of the fresh issue was deployed?</h2>
<p>₹8,300 crore gross less ₹186.6 crore estimated costs gave ₹8,113.4 crore originally planned.
Selling shareholders retained offer-for-sale proceeds {link(notes['ofs'])}. The original plan ran through FY2027 {link(notes['horizon'])}.</p>
<p>Each bar uses that filing’s own reported net proceeds. Cumulative utilization, not annual spending.</p>""")
    parts.extend(bar(r['period_end'],r['utilization_pct'],100,fmt(r['utilization_pct'])+'%') for r in totals)
    parts.append(table(['Period','Net ₹ cr','Used ₹ cr','Unused ₹ cr','Source'],
                       [[r['period_end'],fmt(r['reported_base_crore']),fmt(r['used_crore']),
                         fmt(r['reported_unused_crore']),link(r)] for r in totals]))
    parts.append(f"""<p>FY22 general purposes shows ₹1,974 million on one line and ₹1,977 million in its subtotal.
Only the reconciled grand total is plotted {link(notes['discrepancy'])}.
Unused issue expenses of ₹6 crore raised the net pool to ₹8,119.4 crore {link(notes['transfer'])}.
Later statements report whole crores.</p><h3>September 2026 allocation · ₹ crore</h3>""")
    parts.append(table(['Purpose','IPO plan','Latest basis','Spent','Source'],
                       [[label,fmt(r['original_crore']),fmt(r['reported_base_crore']),fmt(r['used_crore']),link(r)]
                        for label,r in zip(['Ecosystem','Initiatives and partnerships','General purposes'],data['proceeds'][-3:])]))
    parts.append(f"""<aside>The ₹1,686 crore outstanding on 1 July 2026 could be used across objects 1 and 2 through 31 March 2029 under revised terms {link(notes['amendment'])}.
₹1,486 crore remained at September end. No missed-deadline conclusion is supported.</aside></section>
<section id="language"><h2>What the prospectus actually said</h2>
<p>Expand each entry to inspect the evidence. Aspirations lack a testable definition or deadline. Spending is distinct from operating success.</p>""")
    for r in data['objectives']:
        parts.append(f"""<details><summary>{escape(r['indicator'])} · {r['status']}</summary>
<p>{r['method']} · {escape(r['interpretation'])}</p><blockquote>{escape(r['ipo_excerpt'])} {link(r,'ipo_')}</blockquote>""")
        if r['actual_excerpt']:
            parts.append(f"""<blockquote>{escape(r['actual_excerpt'])} {link(r,'actual_')}</blockquote>""")
        parts.append('</details>')
    parts.append('</section><section id="audit"><h2>Pilot coverage and evidence</h2>')
    parts.append(table(['Issuer ID','IPO candidate excerpts','Reviewed comparisons','Evidence'],
                       [[r['company_id'],r['candidate_excerpts'],r['reviewed_comparisons'],r['status']] for r in data['coverage']]))
    parts.append('<p>Candidate excerpts may overlap. Unknown release dates block predictive use. Company statements are attributed to the issuer.</p>')
    for name in ['ipo_disclosures.csv','ipo_objectives.csv','performance_comparison.csv',
                 'proceeds_utilization.csv','coverage.csv','disclosure_evidence.json']:
        parts.append(f'<a href="{name}">{name}</a><br>')
    (out/'review.html').write_text('\n'.join(parts)+'</section></main></html>',encoding='utf8')
