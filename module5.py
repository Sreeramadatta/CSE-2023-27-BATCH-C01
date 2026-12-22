"""Offline, retrospective IPO evidence comparison. No model inputs or outcome labels."""
import csv
import hashlib
import json
import re
from pathlib import Path

from m5_review import render

DATA = Path('data')
OUT = DATA / 'module5'


def read(path):
    with (DATA/path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(folder, name, rows):
    with (folder/(name+'.csv')).open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def number(token, unit):
    if token == '-':
        return None
    value = float(token.strip('()').replace(',', ''))
    return (-value if token.startswith('(') else value) / {'million':10, 'crore':1}[unit]


def ratio(a, b):
    return a/b if a is not None and b is not None and b > 0 else None


def date_guard(before, after, listing):
    if before['company_id'] != after['company_id']:
        raise ValueError('issuer mismatch')
    if not before['period_end'] < listing < after['period_start'] <= after['period_end']:
        raise ValueError('period overlaps listing')
    if before['duration'] != after['duration'] or before['scope'] != after['scope']:
        raise ValueError('incompatible basis')


def evidence(doc, page, text):
    return {**{k: doc[k] for k in ('company_id','document_id','file_hash','document_type',
                                   'publication_date','publication_timestamp','period_end',
                                   'direct_download_url','local_file_path')},
            'cover_date':doc.get('cover_date',''),'page':int(page),'excerpt':text,'predictive_clearance':False}


def compare(key, label, before, after, start, end, unit, method, note, status='Observed'):
    if after and before['company_id']!=after['company_id']:
        raise ValueError('wrong company')
    if after and before['publication_date'] and after['period_end'] < before['publication_date']:
        raise ValueError('observation predates disclosure')
    change = None
    if None not in (start,end) and method!='Quantified intended use':
        change = round(end-start,8)
    result = dict(company_id=before['company_id'],comparison_id=key,indicator=label,
                  baseline=start,observation=end,unit=unit,method=method,status=status,
                  change=change,change_unit=('percentage points' if unit=='%' else unit) if change is not None else '',
                  interpretation=note,predictive_clearance=False)
    for prefix,source in [('ipo',before),('actual',after)]:
        for k in before:
            if k not in ('company_id','predictive_clearance'):
                result[prefix+'_'+k] = (source or {}).get(k)
    return result


class Filing:
    """Read cached pages after checking the reviewed version and original PDF."""
    def __init__(self, doc):
        self.doc = doc
        with Path('m5_sources.csv').open(encoding='utf8',newline='') as f:
            if not any(all(doc[k]==v for k,v in row.items()) for row in csv.DictReader(f)):
                raise ValueError('Review changed document before using curated page rules')
        with Path(doc['local_file_path']).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=doc['file_hash']:
                raise ValueError('PDF hash mismatch')
        path, = (DATA/'module2/pages').glob(doc['file_hash']+'-*.jsonl')
        with path.open(encoding='utf8') as f:
            self.pages = [' '.join(json.loads(line)['raw'].split()) for line in f]

    def find(self, page, pattern):
        matches = list(re.finditer(pattern,self.pages[page-1]))
        if len(matches)!=1:
            raise ValueError(f'Review page {page}, expected one match for {pattern}')
        return evidence(self.doc,page,matches[0][0])


def quarterly(docs, listing, report_facts, baseline_facts):
    """For any pilot, match a reviewed restated IPO quarter to the same season."""
    result = []
    for b in baseline_facts:
        if not (b['document_id'] in docs and b['document_type']=='prospectus' and
                b['period_role']=='pre-IPO restated' and b['duration']=='quarter' and
                b['metric']=='revenue_operations' and b['normalized_unit']=='INR' and
                b['scope']=='consolidated' and b['status'].startswith('visual ')):
            continue
        cid = b['company_id']
        if any(docs[b['document_id']][k]!=b[k] for k in ('company_id','file_hash','publication_date')):
            raise ValueError('stale prospectus evidence')
        for r in report_facts:
            if not (r['company_id']==cid and r['document_type']=='quarterly' and
                    r['metric']==b['metric'] and r['period_end'][5:]==b['period_end'][5:] and
                    r['normalized_unit']=='INR' and r['period_role']=='current' and r['restated']=='False'):
                continue
            d = docs[r['document_id']]
            if not d['period_start'] or d['period_start']<=listing[cid]:
                continue
            date_guard(b,{**r,'period_start':d['period_start']},listing[cid])
            if any(d[k]!=r[k] for k in ('period_end','company_id','file_hash','publication_date')):
                raise ValueError('stale report evidence')
            x,y = [float(v['normalized_value'])/1e7 for v in (b,r)]
            before = evidence(docs[b['document_id']],b['page'],b['source_line'])
            before['period_end'] = b['period_end']
            result.append(compare(cid+'-revenue-'+b['period_end']+'-'+r['period_end'],
                                  'Same-season revenue',before,evidence(d,r['page'],r['source_line']),
                                  x,y,'INR crore','Restated vs reported consolidated quarter',
                                  'Level comparison only. Intervening years and scope changes may matter.'))
    return sorted(result,key=lambda r:r['comparison_id'])


def financial(ipo,annual,verified):
    """Reviewed column positions for the Paytm 2021 prospectus and FY26 consolidated accounts."""
    old = ipo.pages[289]
    if 'June 30, 2021 June 30, 2020 March 31, 2021 March 31, 2020 March 31, 2019' not in old:
        raise ValueError('recheck IPO columns')
    def line(f,p,label,pattern):
        return f.find(p,re.escape(label)+' '+pattern)
    def values(e,n,unit):
        return [number(x,unit) for x in e['excerpt'].split()[-n:]]

    rev = line(ipo,290,'Revenue from operations 14',r'8,908 5,512 28,024 32,808 32,320')
    pat = line(ipo,290,'Restated Loss for the period / year',r'\(3,819\) \(2,844\) \(17,010\) \(29,424\) \(42,309\)')
    sales = line(annual,265,'Revenue from operations 14','8,437 6,900')
    profit = line(annual,265,'Profit/(Loss) for the year',r'552 \(663\)')
    _,_,s0,prior,_ = values(rev,5,'million')
    p0 = values(pat,5,'million')[2]
    s1,previous = values(sales,2,'crore')
    p1 = values(profit,2,'crore')[0]
    if s1!=float(verified['revenue_operations'])/1e7 or p1!=float(verified['profit_after_tax'])/1e7:
        raise ValueError('M4 annual cross-check failed')
    ca = line(ipo,289,'Total Current Assets','74,157 62,094 73,998 64,357 66,709')
    cl = line(ipo,289,'Total Current Liabilities','27,369 18,204 21,552 16,660 27,219')
    ca1 = line(annual,264,'Total Current Assets','19,341 17,085')
    cl1 = line(annual,264,'Total Current Liabilities','7,596 6,187')
    debt = line(ipo,289,'Borrowings 12(a)','4,760 2,534 5,449 2,087 6,962')
    debt1 = line(annual,264,'Borrowings 12(a)','- 5')
    def pair(a,b):
        return dict(a,excerpt=a['excerpt']+' | '+b['excerpt'])
    def annual_row(key,label,a,b,x,y,unit,method,note,status='Observed'):
        return compare('pa-'+key,label,dict(a,period_end='2021-03-31'),b,x,y,unit,method,note,status)
    return [
        annual_row('sales','Revenue from operations',rev,sales,s0,s1,'INR crore','Consolidated fiscal years',
                   'Reported scale increased. Different business mix and accounting periods limit attribution.'),
        annual_row('growth','Annual revenue growth',rev,sales,100*(s0/prior-1),100*(s1/previous-1),'%',
                   'FY21 vs FY20 and FY26 vs FY25, 100 × (sales / prior sales − 1)',
                   'Two within-report growth rates. No causal inference.'),
        annual_row('pat','Profit after tax',pat,profit,p0,p1,'INR crore','Consolidated group result',
                   'Loss to profit. Percentage growth across zero suppressed.'),
        annual_row('margin','Net margin',pair(pat,rev),pair(profit,sales),100*p0/s0,100*p1/s1,'%',
                   '100 × group PAT / revenue from operations','Includes non-operating effects.'),
        annual_row('liquidity','Current ratio',pair(ca,cl),pair(ca1,cl1),
                   ratio(values(ca,5,'million')[2],values(cl,5,'million')[2]),
                   ratio(values(ca1,2,'crore')[0],values(cl1,2,'crore')[0]),'times',
                   'March current assets / current liabilities','Balance-sheet snapshots only.'),
        annual_row('debt','Current borrowings',debt,debt1,values(debt,5,'million')[2],None,'INR crore',
                   'Borrowings line only','FY26 shows a dash. No numeric zero or total-debt conclusion.',
                   'Insufficient evidence'),
        annual_row('operations','Operating margin',rev,sales,None,None,'%',
                   'Requires a common operating-profit definition','No comparable reviewed operating numerator.',
                   'Insufficient evidence')]


def proceeds(ipo,files):
    plan = ipo.find(128,r'Growing and strengthening.*?Total Net Proceeds 81,134')
    horizon = ipo.find(128,r'We intend to deploy.*?needs of the Company\.')
    gross = ipo.find(127,r'Gross proceeds of the Fresh Issue.*?Net Proceeds 81,134')
    ofs = ipo.find(127,r'Our Company will not receive.*?Net Proceeds\.')
    amendment = files['2026-09-30'].find(10,r'During the quarter ended September 30, 2026, the Holding Company.*?31 March 2029\.')
    transfer = files['2024-03-31'].find(402,r'During the quarter ended June 30, 2023, un-utilised IPO issue expenses.*?Objects of the Offer\.')
    amounts = re.findall(r'\b\d{1,2},\d{3}\b',plan['excerpt'])
    if amounts!=['43,000','20,000','18,134','81,134']:
        raise ValueError('allocation basis changed')
    original = dict(zip('ABCT',[number(x,'million') for x in amounts]))
    layout = [('2022-03-31',270),('2023-03-31',448),('2024-03-31',402),('2025-03-31',334),
              ('2026-03-31',351),('2026-06-30',7),('2026-09-30',9)]
    rows = []
    for end,page in layout:
        f = files[end]
        unit = 'million' if end<'2026' else 'crore'
        labels = {'T':'A+B+C'}
        if end=='2026-09-30':
            labels.update(A='A',B='B',C='C')
        for k,label in labels.items():
            e = f.find(page,re.escape('Total ('+label+') ')+r'[\d,]+\*? [\d,]+ (?:[\d,]+|-)')
            base,used,left = [number(x.rstrip('*'),unit) for x in e['excerpt'].split()[-3:]]
            if abs(base-used-(left or 0))>0.001 or not 0<=used<=base:
                raise ValueError('unreconciled proceeds')
            rows.append(dict(**e,object_code=k,original_crore=original[k],reported_base_crore=base,
                             ipo_publication_date=plan['publication_date'],
                             residual_terms_page=10 if end=='2026-09-30' else None,
                             revised_residual_deadline='2029-03-31' if end=='2026-09-30' else None,
                             used_crore=used,reported_unused_crore=left,utilization_pct=100*used/base,
                             source_unit=unit,ipo_document_id=plan['document_id'],ipo_page=128,
                             note='Conflicting C subtotal. Grand total only.' if end=='2022-03-31' else
                             'Residual A/B fungibility approved this quarter' if end=='2026-09-30' else ''))
    total = rows[-4]
    if sum(r['used_crore'] for r in rows[-3:])!=total['used_crore']:
        raise ValueError('object totals disagree')
    discrepancy = files['2022-03-31'].find(270,r'General corporate purposes 18,134 1,974 16,160 Total \(C\) 18,134 1,977 16,157')
    return rows,dict(plan=plan,horizon=horizon,gross=gross,ofs=ofs,amendment=amendment,
                     transfer=transfer,discrepancy=discrepancy)


def objectives(ipo,annual,latest,notes,rows):
    mission = ipo.find(166,r'Our mission is to bring half a billion Indians into the mainstream economy\.')
    strategy = ipo.find(127,r'We acquire consumers through marketing.*?cloud and software\.')
    outlook = ipo.find(127,r'We have not made substantial investments.*?future either\.')
    risk = ipo.find(38,r'We have a history of net losses.*?profitability\.')
    bank = ipo.find(40,r'We offer some of our services in partnership.*?results of operations\.')
    letter = annual.find(6,r'Our business is now sustainably profitable.*?before\.')
    update = latest.find(10,r'On April 24, 2026, the Reserve Bank.*?service partnerships with PPBL\.')
    results = []
    def add(key,kind,source,actual,status,note,amount=None,used=None,window=''):
        row = compare('pa-'+key,key,source,actual,amount,used,'INR crore' if amount else '',
                      kind,note,status)
        results.append(dict(row,original_window=window,deadline_judgment=False))
    add('Inclusion mission','Aspiration',mission,None,'Not measurable',
        'No defined inclusion measure or deadline. Registered consumers are not a substitute.')
    add('Customer acquisition','General strategy',strategy,None,'Not measurable',
        'Operating approach with no quantified acquisition threshold.')
    add('Fixed asset intention','Forward-looking statement',outlook,None,'Not measurable',
        'Substantial is undefined. No cap or deadline.')
    add('Profitability commentary','Risk disclosure',risk,letter,'Observed',
        'Management later describes profitability. One profitable year does not establish sustainability.')
    add('Bank dependency','Risk disclosure',bank,update,'Observed',
        'Issuer reports licence cancellation and no continuing material partnership. No loss attribution.')
    for r,label in zip(rows[-4:],['Total deployment','Ecosystem','Initiatives and partnerships','General purposes']):
        actual = {k:r[k] for k in notes['plan']}
        add(label,'Quantified intended use',notes['plan'],actual,
            'In progress' if r['reported_unused_crore'] else 'Observed',
            'Cumulative spend only. See FY24 p.402 for expense transfer and Sep 2026 p.10 for residual A/B flexibility through March 2029.',
            r['original_crore'],r['used_crore'],'Through FY2027, original intention (p.128)')
    return results


def main(out=OUT):
    documents = read('module3/document_features.csv')
    docs = {d['document_id']:d for d in documents}
    listing = {r['company_id']:r['listing_date'] for r in read('manifests/companies.csv')}
    if len(docs)!=len(documents) or any(d['validation_status']!='verified' for d in documents):
        raise ValueError('review document versions')
    prospects = {d['company_id']:d for d in documents if d['document_type']=='prospectus'}
    if len(prospects)!=sum(d['document_type']=='prospectus' for d in documents):
        raise ValueError('ambiguous prospectus')
    paytm = prospects['pa']
    ipo = Filing(paytm)
    cover = ipo.find(1,'PROSPECTUS Dated November 11, 2021')
    paytm['cover_date'] = cover['cover_date'] = '2021-11-11'
    def report(end):
        kind = 'annual' if end.endswith('03-31') else 'quarterly'
        d, = [d for d in documents if d['company_id']=='pa' and d['period_end']==end and d['document_type']==kind]
        if d['publication_date'] and d['publication_date']<end:
            raise ValueError('invalid release date')
        return Filing(d)
    files = {end:report(end) for end in [f'{year}-03-31' for year in range(2022,2027)]+['2026-06-30','2026-09-30']}
    annual = files['2026-03-31']
    checked, = [r for r in read('module4/annual_context.csv') if r['document_id']==annual.doc['document_id']]
    if checked['file_hash']!=annual.doc['file_hash']:
        raise ValueError('stale annual context')
    comparisons = financial(ipo,annual,checked)
    facts = read('module4/financial_evidence.csv')
    comparisons += quarterly(docs,listing,facts,read('module2/verified_metrics.csv'))
    uses,notes = proceeds(ipo,files)
    notes['cover'] = cover
    goals = objectives(ipo,annual,files['2026-09-30'],notes,uses)
    comparisons.extend({k:r[k] for k in comparisons[0]} for r in goals)
    disclosures = []
    for r in comparisons:
        disclosures.append(dict(comparison_id=r['comparison_id'],company_id=r['company_id'],
                                category=r['method'] if r['comparison_id'] in {g['comparison_id'] for g in goals}
                                else 'Historical disclosure',
                                **{k[4:]:v for k,v in r.items() if k.startswith('ipo_')},
                                predictive_clearance=False))
    for key in ('gross','ofs','horizon'):
        disclosures.append(dict(comparison_id='pa-'+key,category='Offer terms',**notes[key]))
    candidates = read('module4/ipo_evidence.csv')
    coverage = []
    for cid in listing:
        source = prospects.get(cid,{})
        matches = [r for r in candidates if r['document_id']==source.get('document_id')]
        count = sum(r['company_id']==cid for r in comparisons)
        coverage.append(dict(company_id=cid,prospectus=source.get('document_id'),candidate_excerpts=len(matches),
                             reviewed_comparisons=count,report_facts=sum(r['company_id']==cid for r in facts),
                             status='Descriptive case' if count else 'Insufficient evidence'))
    if len({r['comparison_id'] for r in comparisons})!=len(comparisons):
        raise ValueError('duplicate comparisons')
    out.mkdir(exist_ok=True)
    for name,rows in [('ipo_disclosures',disclosures),('ipo_objectives',goals),('performance_comparison',comparisons),
                      ('proceeds_utilization',uses),('coverage',coverage)]:
        write(out,name,rows)
    bundle = dict(coverage=coverage,comparisons=comparisons,objectives=goals,proceeds=uses,
                  supporting_evidence=notes,verified_deadline_commitments=0,predictive_clearance=False)
    (out/'disclosure_evidence.json').write_text(json.dumps(bundle,indent=2,ensure_ascii=False),encoding='utf8')
    render(out,bundle)
    print(len(comparisons),'comparisons,',len(goals),'objective and narrative rows,',len(uses),'proceeds rows')


if __name__=='__main__':
    main()
