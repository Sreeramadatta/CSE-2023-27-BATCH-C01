import json
import pytest

import module5 as m


def test_units_and_dash():
    assert m.number('81,134','million')==8113.4
    assert m.number('(17,010)','million')==-1701
    assert m.number('6,633','crore')==6633
    assert m.number('-','crore') is None
    assert m.ratio(1,0) is None


def test_temporal_and_scope():
    b = dict(company_id='et',period_end='2021-06-30',scope='consolidated',duration='quarter')
    a = dict(b,period_start='2022-04-01',period_end='2022-06-30')
    m.date_guard(b,a,'2021-07-23')
    for changes in [dict(company_id='ny'),dict(scope='standalone'),dict(duration='year'),
                    dict(period_start='2021-07-01'),dict(period_start='2023-04-01')]:
        with pytest.raises(ValueError):
            m.date_guard(b,dict(a,**changes),'2021-07-23')


def test_wrong_time_or_issuer():
    b = dict(company_id='pa',publication_date='2021-11-15')
    for issuer,period in [('pa','2021-09-30'),('sw','2025-03-31')]:
        with pytest.raises(ValueError):
            m.compare('a','b',b,dict(company_id=issuer,period_end=period),0,1,'','','')


@pytest.mark.parametrize('cid',['et','ny','sw'])
def test_new_pilot_matching(cid):
    common = dict(company_id=cid,duration='quarter',scope='consolidated',metric='revenue_operations',
                  status='visual match',normalized_unit='INR',page='1',source_line='fixture',
                  publication_timestamp='',direct_download_url='',local_file_path='')
    b = dict(common,document_id='ipo',file_hash='a',document_type='prospectus',normalized_value='10000000',
             period_end='2021-06-30',period_role='pre-IPO restated',publication_date='2021-10-05')
    a = dict(common,document_id='report',file_hash='b',document_type='quarterly',normalized_value='20000000',
             period_start='2022-04-01',period_end='2022-06-30',period_role='current',restated='False',publication_date='')
    docs = {'ipo':b,'report':a}
    rows = m.quarterly(docs,{cid:'2021-10-07'},[a,dict(a,period_end='2022-09-30')],[b])
    assert len(rows)==1 and rows[0]['change']==1
    assert not rows[0]['predictive_clearance']
    with pytest.raises(ValueError):
        m.quarterly(docs,{cid:'2021-10-07'},[dict(a,file_hash='other')],[b])


@pytest.fixture(scope='module')
def bundle(tmp_path_factory):
    out = tmp_path_factory.mktemp('m5')
    m.main(out)
    first = {p:p.read_bytes() for p in out.iterdir()}
    m.main(out)
    assert all(p.read_bytes()==v for p,v in first.items())
    return json.loads((out/'disclosure_evidence.json').read_text(encoding='utf8'))


def test_annual_and_quarterly(bundle):
    by_id = {r['comparison_id']:r for r in bundle['comparisons']}
    assert by_id['pa-sales']['baseline']==2802.4
    assert by_id['pa-pat']['change']==2253
    assert by_id['pa-growth']['observation']==pytest.approx(100*(8437/6900-1))
    assert by_id['pa-margin']['baseline']==pytest.approx(-1701/2802.4*100)
    assert by_id['pa-liquidity']['observation']==pytest.approx(19341/7596)
    assert by_id['pa-debt']['observation'] is None
    assert by_id['pa-revenue-2021-06-30-2026-06-30']['change']==1557.2


def test_plan_revision(bundle):
    totals = [r for r in bundle['proceeds'] if r['object_code']=='T']
    assert totals[0]['used_crore']==949.8
    assert totals[2]['reported_base_crore']==pytest.approx(8113.4+6)
    assert all(not r['revised_residual_deadline'] for r in totals[:-1])
    assert totals[-1]['revised_residual_deadline']=='2029-03-31'
    assert totals[-1]['utilization_pct']==pytest.approx(6633/8119*100)
    assert '1,977' in bundle['supporting_evidence']['discrepancy']['excerpt']


def test_no_deadline_verdict(bundle):
    assert all(not r['deadline_judgment'] for r in bundle['objectives'])
    assert all(r['status'] in {'Observed','Not measurable','In progress','Insufficient evidence'}
               and not r['predictive_clearance'] for r in bundle['comparisons'])
    row = bundle['comparisons'][0]
    assert row['ipo_cover_date']=='2021-11-11' and row['ipo_publication_date']=='2021-11-15'
    assert row['ipo_page']==290 and row['actual_page']==265
    assert not row['actual_publication_date']
    assert row['ipo_file_hash'] in row['ipo_local_file_path']
