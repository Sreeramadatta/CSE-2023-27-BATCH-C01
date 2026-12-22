import csv
from datetime import date, timedelta
from pathlib import Path

import pytest

import module4 as m
from m4_market import price, drawdown, features


def test_loss_and_zero():
    assert m.ratio(-5,100)==-.05
    for v in [None,0,-1]:
        assert m.ratio(5,v) is None
        assert m.growth(10,v) is None
    assert m.growth(-5,10) is None


def test_exact_quarter_history():
    h = {('a','2026-03-31'):dict(revenue_operations=2),
         ('a','2025-09-30'):dict(revenue_operations=1),
         ('b','2025-12-31'):dict(revenue_operations=1)}
    result = m.trends(h,'a','2026-03-31')
    assert result['revenue_qoq'] is None and result['revenue_ttm'] is None
    assert m.lag('2026-03-31',1)=='2025-12-31'


def test_reject_misaligned_facts():
    doc = dict(company_id='pa',document_type='quarterly',period_end='2026-09-30',
               file_hash='abc',document_id='1')
    r = dict(doc,metric='assets',scope='consolidated',status='visual match',restated='False',
             normalized_unit='INR',period_role='current',duration='as_at',normalized_value='50')
    assert m.accept(r,doc)
    for k,v in dict(duration='year',period_end='2026-06-30',normalized_unit='crore',
                    scope='standalone',period_role='comparative',restated='True',file_hash='xyz',
                    normalized_value='nan',status='unverified',metric='cash_operating').items():
        assert not m.accept(dict(r,**{k:v}),doc)
    with pytest.raises(ValueError):
        m.extract(doc,[r,r])


def test_no_early_adjustment():
    day = '2022-11-09'
    assert price('NYKAA',day,600,day)==600
    assert price('NYKAA',day,600,'2022-11-10')==100
    assert price('NYKAA','2022-11-10',110,'2022-11-10')==110
    with pytest.raises(ValueError):
        price('PAYTM','2022-11-10',110,day)


def test_trailing_only():
    dates = [(date(2026,1,1)+timedelta(i)).isoformat() for i in range(65)]
    book = {k:{d:dict(close=10+i,volume=100) for i,d in enumerate(dates)}
            for k in ['TEST','NIFTY500_PRI','NIFTY500_TRI']}
    a = features(book,'TEST',dates[-2])
    assert a['beta_63']==pytest.approx(1)
    book['TEST'][dates[-1]]['close']=10000
    assert features(book,'TEST',dates[-2])==a
    del book['TEST'][dates[-5]]
    assert features(book,'TEST',dates[-2])['return_21'] is None
    assert features(book,'TEST','2026-06-30')['close'] is None


def test_drawdown():
    assert drawdown([100,80,125,100,75])==pytest.approx(-.4)


def test_release_guards():
    d = dict(document_id='a',file_hash='h',company_id='pa',period_end='2025-12-31',
             publication_date='',publication_timestamp='',direct_download_url='',document_type='annual')
    assert not m.release_audit(d,{'a':d},[])['predictive_clearance']
    with pytest.raises(ValueError):
        m.release_audit(d,{'a':dict(d,file_hash='old')},[])
    d['publication_date']='2025-12-30'
    with pytest.raises(ValueError):
        m.release_audit(d,{'a':d},[])


def test_pilot_rebuild(tmp_path,monkeypatch):
    monkeypatch.setattr(m,'OUT',tmp_path)
    m.main()
    files = {p:p.read_bytes() for p in tmp_path.iterdir()}
    m.main()
    assert all(p.read_bytes()==b for p,b in files.items())
    def read(name):
        with (tmp_path/(name+'.csv')).open(encoding='utf8') as f:
            return list(csv.DictReader(f))
    rows = read('integrated_features')
    assert set(rows[0])=={r['field'] for r in read('feature_dictionary')}
    assert all(r['predictive_clearance']=='False' and not r['total_return']
               and r['market_date']<=r['period_end'] for r in rows)
    q = next(r for r in rows if r['company_id']=='pa' and r['period_end']=='2026-09-30')
    for k,v in dict(net_margin=225/2648,revenue_qoq=2648/2448-1,revenue_yoy=2648/2061-1,
                    return_21=1678/1717.1-1,drawdown_21=1635.8/1849.9-1).items():
        assert float(q[k])==pytest.approx(v)
    assert float(read('action_review')[0]['adjusted_price_return'])==pytest.approx(188.25/(1060.3/6)-1)
    assert q['publication_date']>q['market_date']
    assert all(r['document_type']!='prospectus' for r in read('financial_evidence'))
