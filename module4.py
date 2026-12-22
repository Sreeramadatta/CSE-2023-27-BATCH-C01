"""Build descriptive reporting-period joins from approved upstream artifacts."""
import csv
import hashlib
import json
import math
import re
from datetime import datetime
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from m4_market import features, price, EX, SOURCE

DATA = Path('data')
OUT = DATA / 'module4'
MARKET = 'market_intake/2026-12-21/'
METRICS = 'revenue_operations other_income total_income total_expenses profit_before_tax profit_after_tax eps_basic eps_diluted'.split()
BALANCES = 'assets equity liabilities cash_equivalents'.split()
CASH = 'cash_operating cash_investing cash_financing'.split()
RATIOS = {'net_margin':('profit_after_tax','revenue_operations'),
          'pretax_margin':('profit_before_tax','revenue_operations'),
          'expense_income':('total_expenses','total_income'),
          'equity_assets':('equity','assets'), 'liabilities_assets':('liabilities','assets'),
          'cash_assets':('cash_equivalents','assets')}
NLP = 'mean_positive mean_negative mean_neutral polarity chunk_count lm_polarity'.split()
NLP += ['mentions_'+x for x in 'regulatory competition operational financial liquidity legal third_party uncertainty'.split()]
DOC = 'document_id file_hash publication_date publication_timestamp direct_download_url'.split()
KEY = ['company_id','period_end']
TRENDS = ['revenue_qoq','revenue_yoy','margin_change_qoq','eps_growth_qoq','revenue_ttm','prior_document','year_ago_document']


def write(name, rows, fields=None):
    with (OUT / (name+'.csv')).open('w',newline='',encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields or list(rows[0]), extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def ratio(a,b):
    return a/b if a is not None and b is not None and b > 0 else None


def growth(a,b):
    v = ratio(a,b)
    return v-1 if v is not None and a >= 0 else None


def lag(end,n):
    d = date.fromisoformat(end)
    y,m = divmod(d.year*12+d.month-1-3*n,12)
    return date(y,m+1,31 if m+1 in (3,12) else 30).isoformat()


def trends(history, cid, end):
    q = [history.get((cid,lag(end,i)),{}) for i in range(5)]
    rev = [x.get('revenue_operations') for x in q]
    a,b = q[0].get('net_margin'),q[1].get('net_margin')
    return dict(revenue_qoq=growth(rev[0],rev[1]), revenue_yoy=growth(rev[0],rev[4]),
                margin_change_qoq=a-b if None not in (a,b) else None,
                eps_growth_qoq=growth(q[0].get('eps_basic'),q[1].get('eps_basic')),
                revenue_ttm=sum(rev[:4]) if None not in rev[:4] else None,
                prior_document=q[1].get('document_id'),year_ago_document=q[4].get('document_id'))


def accept(r,doc):
    metric = r['metric']
    duration = 'year' if doc['document_type']=='annual' else 'quarter'
    if metric in BALANCES:
        duration = 'as_at'
    elif metric in CASH:
        duration = 'half_year'
    return (metric in METRICS+BALANCES+CASH and r['duration']==duration and
            r['period_role']=='current' and r['restated']=='False' and
            r['scope']=='consolidated' and r['status'] in ('visual match','visual transcription')
            and r['normalized_unit']==('INR/share' if metric.startswith('eps_') else 'INR')
            and all(r[k]==doc[k] for k in KEY+['document_id','file_hash','document_type'])
            and math.isfinite(float(r['normalized_value'])))


def extract(doc, facts):
    row = {k:doc.get(k) for k in DOC+NLP}
    for k in METRICS+BALANCES+CASH:
        row[k] = None
    for r in facts:
        k = r['metric']
        if row[k] is not None:
            raise ValueError('ambiguous verified fact '+k)
        row[k] = float(r['normalized_value'])
    for name,(a,b) in RATIOS.items():
        row[name] = ratio(row[a],row[b])
    for k in CASH:
        row[k+'_half_year'] = row.pop(k)
    return row


def release_audit(doc, index, inputs):
    original = index[doc['document_id']]
    if any(doc[k]!=original[k] for k in KEY+DOC+['document_type']):
        raise ValueError('stale NLP metadata, refresh earlier modules')
    end, published = doc['period_end'],doc['publication_date']
    if published and end and date.fromisoformat(published)<date.fromisoformat(end):
        raise ValueError('publication before reporting period end')
    candidate = None
    if doc['document_type']=='quarterly':
        pages = list((DATA/'module2/pages').glob(doc['file_hash']+'-*.jsonl'))
        if len(pages)==1:
            with pages[0].open(encoding='utf8') as f:
                line = f.readline()
            inputs.append(dict(path=pages[0].as_posix()+'#first-line-utf8',
                               sha256=hashlib.sha256(line.encode()).hexdigest()))
            raw = json.loads(line)['raw']
            match = re.search(r'([A-Z][a-z]+ \d{1,2}, \d{4})\s+BSE Limited',raw)
            if match:
                candidate = datetime.strptime(match[1],'%B %d, %Y').date().isoformat()
    return dict(**{k:doc[k] for k in KEY+DOC+['document_type']},cover_letter_page1=candidate,
                timing_status='review exchange timestamp' if published else 'publication unresolved',
                predictive_clearance=False)


def main():
    from m4_review import review
    OUT.mkdir(exist_ok=True)
    inputs = []
    def read(name):
        p = DATA / name
        inputs.append(dict(path=p.as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
        with p.open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))

    symbols = {r['company_id']:r['nse_symbol'] for r in read('manifests/companies.csv')}
    calendar = read('manifests/financial_calendar.csv')
    ipos = read('module3/ipo_features.csv')
    reports = read('module3/period_features.csv')
    index = {r['document_id']:r for r in read('manifests/documents_index.csv')}
    write('release_audit',[release_audit(d,index,inputs) for d in ipos+reports])
    ipo = {r['company_id']:r for r in ipos}
    if len(ipo)!=len(ipos) or any(d['validation_status']!='verified' for d in reports+ipos):
        raise ValueError('review document selection')
    docs = {d['document_id']:d for d in reports}
    quarters = {}
    for d in reports:
        if d['document_type']=='quarterly':
            key = (d['company_id'],d['period_end'])
            if key in quarters:
                raise ValueError('review revised filing '+str(key))
            quarters[key] = d
    facts = defaultdict(list)
    verified = read('module2/verified_metrics.csv')
    for r in verified:
        i = r['document_id']
        if i in docs and accept(r,docs[i]):
            facts[i].append(r)
    used = [r for group in facts.values() for r in group]
    write('financial_evidence',used,list(verified[0]))
    disclosures = [r for r in read('module2/ipo_disclosures.csv')
                   if r['document_id']==ipo.get(r['company_id'],{}).get('document_id')
                   and r['file_hash']==ipo[r['company_id']]['file_hash'] and r['ocr_used']=='False']
    write('ipo_evidence',disclosures)
    history = {k:extract(d,facts[d['document_id']]) for k,d in quarters.items()}
    annual = [dict(company_id=d['company_id'],period_end=d['period_end'],predictive_clearance=False,
                   **extract(d,facts[d['document_id']])) for d in reports if d['document_type']=='annual']
    write('annual_context',annual)
    book = defaultdict(dict)
    manifest = read(MARKET+'manifest.csv')
    hashes = {r['file']:r['sha256'] for r in manifest}
    for r in read(MARKET+'daily.csv'):
        day = r['date']
        series = book[r['series']]
        if day in series or r['file'] not in hashes or float(r['close'])<=0:
            raise ValueError('check market audit')
        series[day] = dict(close=float(r['close']),volume=int(r['volume']) if r['volume'] else None)
    ny = book['NYKAA']
    prev = max(t for t in ny if t<EX)
    old,new = ny[prev]['close'],ny[EX]['close']
    action = dict(symbol='NYKAA',ex_date=EX,record_date='2022-11-11',bonus='5:1',source=SOURCE,
                  previous_day=prev,raw_previous=old,raw_close=new,adjusted_previous=price('NYKAA',prev,old,EX),
                  adjusted_price_return=new*6/old-1)
    write('action_review',[action])
    panel, markets, issues = [],[],[]
    for c in sorted(calendar,key=lambda r:(r['company_id'],r['period_end'])):
        cid,end = c['company_id'],c['period_end']
        if lag(end,0)!=end:
            raise ValueError('invalid quarter end')
        symbol = symbols[cid]
        m = dict(company_id=cid,period_end=end,symbol=symbol,**features(book,symbol,end))
        markets.append(m)
        filing = history.get((cid,end),extract({},[]))
        prospectus = ipo.get(cid,{})
        pre = {'ipo_'+k:prospectus.get(k) for k in DOC+NLP}
        if not prospectus.get('publication_date') or prospectus['publication_date']>end:
            pre = dict.fromkeys(pre)
        sections = Counter(r['section'] for r in disclosures if r['document_id']==pre['ipo_document_id'])
        pre['ipo_sections'] = '|'.join(sorted(sections))
        row = {**m,**filing,**trends(history,cid,end),**pre,'predictive_clearance':False}
        reasons = []
        if not row['document_id']:
            reasons.append('no matched quarterly report')
        if not row['publication_date']:
            reasons.append('no publication date')
        if not row['publication_timestamp']:
            reasons.append('no release timestamp')
        if not row['mean_positive']:
            reasons.append('no usable report narrative')
        if not row['ipo_sections']:
            reasons.append('no eligible IPO evidence')
        if m['market_issue']:
            reasons.append(m['market_issue'])
        reasons.append('descriptive only: unverified total return and release timing')
        row['limitations'] = ' | '.join(reasons)
        panel.append(row)
        for k,v in row.items():
            if v is None or v=='':
                reason = ('no aligned verified numerator or positive denominator' if k in RATIOS else
                          'incomplete comparable history or invalid base' if k in TRENDS else
                          'total return unavailable' if k=='total_return' else
                          'missing or ineligible source field')
                issues.append(dict(company_id=cid,period_end=end,field=k,reason=reason))
    if len(set((r['company_id'],r['period_end']) for r in panel))!=len(panel):
        raise ValueError('duplicate calendar')
    if any(r['market_date'] and r['market_date']>r['period_end'] for r in panel):
        raise ValueError('future market data')
    write('integrated_features',panel)
    cash_names = [k+'_half_year' for k in CASH]
    write('financial_ratios',panel,KEY+DOC+METRICS+BALANCES+cash_names+list(RATIOS))
    write('financial_trends',panel,KEY+['document_id']+TRENDS)
    write('market_features',markets)
    write('missing_features',issues)
    write('input_manifest',inputs)
    coverage = []
    for cid,symbol in symbols.items():
        rows = [r for r in panel if r['company_id']==cid]
        counts = {k:sum(r[k] not in ('',None) for r in rows)
                  for k in ('document_id','revenue_operations','net_margin','revenue_qoq','revenue_yoy',
                            'mean_positive','ipo_sections','close','return_21','beta_63')}
        coverage.append(dict(company_id=cid,symbol=symbol,quarters=len(rows),**counts))
    write('coverage',coverage)
    quality = dict(rows=len(panel),annual_rows=len(annual),verified_inputs=len(verified),used=len(used),
                   excluded_verified=len(verified)-len(used),ipo_excerpts=len(disclosures),
                   nonempty_fields={k:sum(r[k] not in (None,'') for r in panel) for k in panel[0]},
                   missing_publication_dates=sum(not d['publication_date'] for d in reports+ipos),
                   predictive_rows=0,coverage=coverage,action=action)
    (OUT/'feature_quality_report.json').write_text(json.dumps(quality,indent=2),encoding='utf8')
    review(OUT,panel,coverage,action,book,disclosures,used,(RATIOS,METRICS,cash_names,BALANCES,NLP))
    print(len(panel),len(used),len(disclosures),len(issues))


if __name__=='__main__':
    main()
