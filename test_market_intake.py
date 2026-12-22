from decimal import Decimal
import pytest

from market_intake import TRI, PRI, number, parse, unique, monthly

END = '2026-12-21'


def test_indian_format():
    assert number('1,23,45,678.90') == Decimal('12345678.90')
    for s in ['1,23', '', 'NaN', '1e10', '-1']:
        with pytest.raises(ValueError):
            number(s)


def test_index_variants():
    r = parse(TRI, ['NIFTY 500','23 Jul 2021','20900.63','20000'], END)
    assert r['close'] == Decimal('20900.63') and r['net_tri'] == 20000
    for day in ['22 Jul 2021','22 Dec 2026']:
        with pytest.raises(ValueError):
            parse(TRI, ['NIFTY 500',day,'20900.63','20000'], END)
    with pytest.raises(ValueError):
        parse(PRI, ['NIFTY 500','23 Jul 2021','2','3','1','4'], END)


def test_rename_and_optional_field():
    row = 'ZOMATO EQ 08-Apr-2025 10 10 11 9 10 10 10 100 1000 10 50 51'.split()
    assert '_warning' in parse('ETERNAL',row,END)
    row[2] = '09-Apr-2025'
    with pytest.raises(ValueError):
        parse('ETERNAL',row,END)
    row[0] = 'ETERNAL'
    assert parse('ETERNAL',row,END)['close'] == 10


def test_overlaps():
    a = dict(series=PRI,date=END,file='a',record=2,_raw=('a',))
    issues = []
    assert len(unique([a,a],issues)[PRI]) == 1
    assert not unique([a,dict(a,_raw=('b',))],issues)[PRI]
    assert len(issues) == 2


def test_monthly_precision():
    ref = b'date,high,low,volume,pages,source_url\n2022-02-01,994,771.2,1,61,\n'
    data = {'2022-02-01':dict(high=994,low=Decimal('771.15'),volume=1)}
    assert not next(monthly(data,ref))[7]
