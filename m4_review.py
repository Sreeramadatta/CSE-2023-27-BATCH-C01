"""Standalone local evidence page and machine-readable feature definitions."""
import csv
from html import escape
from m4_market import price

TITLE = 'AI based stock investment assessment using IPOs and Financial Report analysis'


def dictionary(out, row, definitions):
    RATIOS, METRICS, CASH, BALANCES, NLP = definitions
    specs = {
        'revenue_qoq':('revenue_operations[t]/revenue_operations[t-1 quarter]-1','sequential sales growth'),
        'revenue_yoy':('revenue_operations[t]/revenue_operations[t-4 quarters]-1','annual sales growth'),
        'revenue_ttm':('sum revenue_operations[t-3:t] inclusive','trailing four quarters of sales'),
        'margin_change_qoq':('net_margin[t]-net_margin[t-1 quarter]','profitability change'),
        'eps_growth_qoq':('eps_basic[t]/eps_basic[t-1 quarter]-1','nonnegative earnings growth'),
        'return_21':('P[t]/P[t-21]-1','trailing stock price change'),
        'pri_return_21':('PRI[t]/PRI[t-21]-1','benchmark price change'),
        'relative_21':('return_21 - pri_return_21','price spread vs PRI only'),
        'sma_21':('mean last 21 P','smoothed price'),
        'volatility_21':('sample sd of 21 simple P returns * sqrt(252)','annualized price variability'),
        'drawdown_21':('min(P/running max(P)-1) over 22 closes','largest peak decline'),
        'volume_change_21':('sum last 21 volumes/sum preceding 21 volumes-1','activity change'),
        'momentum_63':('P[t]/P[t-63]-1','trailing price momentum'),
        'beta_63':('cov(63 P returns,63 PRI returns)/var(63 PRI returns)','price sensitivity'),
        'total_return':('withheld','complete dividend and action history required')}
    specs.update({k:(a+'/'+b,k.replace('_',' ')) for k,(a,b) in RATIOS.items()})
    with (out/'feature_dictionary.csv').open('w',encoding='utf8',newline='') as f:
        w = csv.writer(f)
        w.writerow(['field','formula_inputs','meaning','units','availability','missing_and_limits'])
        for k in row:
            name = k.removeprefix('ipo_')
            unit,when,limit = 'text','source metadata','blank if absent'
            formula,meaning = 'source field',k.replace('_',' ')
            if k in METRICS+BALANCES+CASH:
                formula = 'M2 consolidated current '+k
                unit = 'INR/share' if k.startswith('eps_') else 'INR'
                when = 'verified publication required'
                limit = 'reviewed only, '+('six months' if k in CASH else 'as of period end' if k in BALANCES else 'quarter or separate annual')
            elif k in specs:
                formula,meaning = specs[k]
                unit = {'revenue_ttm':'INR','sma_21':'INR/share','beta_63':'coefficient'}.get(k,'fraction')
                if k in RATIOS or k.startswith(('revenue','margin','eps')):
                    when,limit = 'latest input release required','aligned inputs, positive base, no negative growth operands'
                else:
                    when,limit = 'last observed session through period end','P bonus-aware price only, uninterrupted supplied history, positive base, no dividend adjustment'
            elif name in NLP:
                unit = 'count' if name.startswith(('mentions','chunk')) else 'fraction'
                when,limit = 'filing release required','bounded M3 sample, see MODULE3.md'
                formula = ('mean positive minus mean negative' if name=='polarity' else
                           'M3 '+name+' from selected passages, see MODULE3.md')
            elif k in ('close','volume','pri','tri'):
                unit = {'close':'INR/share','volume':'shares'}.get(k,'index points')
                when,limit = 'market_date close','as supplied, skip stale endpoint'
            w.writerow([k,formula,meaning,unit,when,limit])


def pct(x):
    return 'Unavailable' if x in (None,'') else f'{float(x):.2%}'


def review(out,panel,coverage,action,book,disclosures,used,definitions):
    dictionary(out,panel[0],definitions)
    page = [f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>{TITLE}</title><style>body{{font:17px/1.6 system-ui;max-width:1050px;margin:4% auto;padding:0 3%;color:#163046}}
small,a,h2{{color:#05645f}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:8px;border-bottom:1px solid #ccd}}
section{{overflow:auto}}aside{{background:#edf6f3;padding:18px}}svg{{width:100%;background:#f3f6fa}}
@media print{{section{{break-inside:avoid}}}}</style>
<small>{TITLE}</small><h1>Financial and market evidence</h1>
<aside>Descriptive quarter-end comparison. Reports may have been released later. No row is cleared for prediction.
No investment recommendation. Missing values remain blank in the CSVs.</aside>
<h2>Coverage by company</h2><section><table><tr><th>Issuer<th>Quarters<th>IPO linked<th>Revenue<th>Report NLP<th>Close<th>63-session beta</tr>"""]
    for c in coverage:
        page.append('<tr>'+''.join(f'<td>{c[k]}</td>' for k in ('symbol','quarters','ipo_sections','revenue_operations','mean_positive','close','beta_63'))+'</tr>')
    page.append('</table></section>')
    for c in coverage:
        symbol = c['symbol']
        rows = [r for r in panel if r['symbol']==symbol]
        if not rows:
            continue
        r = rows[-1]
        end = r['period_end']
        page.append(f'<section><h2>{symbol} · {end}</h2>')
        if r['revenue_operations'] is not None:
            page.append(f"""<p>Revenue ₹{r['revenue_operations']/1e7:,.2f} crore · QoQ {pct(r['revenue_qoq'])} · YoY {pct(r['revenue_yoy'])} · Net margin {pct(r['net_margin'])}</p>
<p>Report release date {r['publication_date'] or 'unresolved'} · Mean negative probability {pct(r['mean_negative'])} · Regulatory mentions {r['mentions_regulatory'] or 'unavailable'}</p>
<a href="../module3/review.html">Review selected narratives</a>""")
            source = next(x for x in used if x['document_id']==r['document_id'] and x['metric']=='revenue_operations')
            page.append(f""" · <a href="../../{escape(source['local_file_path'])}#page={source['page']}">Revenue source, p. {source['page']}</a>""")
        else:
            page.append('<p>Quarterly revenue unavailable.</p>')
        evidence = next((x for x in disclosures if x['document_id']==r['ipo_document_id'] and x['section']=='risk'),None)
        if evidence:
            page.append(f"""<p>IPO mean negative probability {pct(r['ipo_mean_negative'])} · <a href="../../{escape(evidence['local_file_path'])}#page={evidence['page']}">Prospectus risk section, p. {evidence['page']}</a></p>""")
        dates = sorted(t for t in book[symbol] if t<=end)
        levels = [price(symbol,t,book[symbol][t]['close'],end) for t in dates]
        if len(levels)>1:
            low,high = min(levels),max(levels)
            points = ' '.join(f'{10+i*880/(len(levels)-1):.1f},{159-148*(v-low)/(high-low or 1):.1f}' for i,v in enumerate(levels))
            page.append(f"""<p>Closing price · ₹{low:,.2f} to ₹{high:,.2f} · {dates[0]} through {dates[-1]}</p>
<svg viewBox="0 0 900 170" role="img" aria-label="{symbol} price by observed session"><polyline points="{points}" stroke="#08776f" fill="none" stroke-width="2"/></svg>
<p>21 sessions · Price change {pct(r['return_21'])} · NIFTY 500 PRI {pct(r['pri_return_21'])} · Maximum drawdown {pct(r['drawdown_21'])}</p>""")
        page.append('</section>')
    page.append(f"""<aside>Charts use observed sessions. Nykaa pre-event prices divided by six for the 10 November 2022 bonus.
Event price change {pct(action['adjusted_price_return'])}. Other corporate actions remain under review.
PRI is a historical price comparator only. NIFTY 500 TRI remains the proposed total-return benchmark.</aside>""")
    for name in ['integrated_features.csv','feature_dictionary.csv','financial_evidence.csv','missing_features.csv','action_review.csv','feature_quality_report.json']:
        page.append(f'<p><a href="{name}">{name}</a></p>')
    (out/'review.html').write_text('\n'.join(page)+'</html>',encoding='utf8')
