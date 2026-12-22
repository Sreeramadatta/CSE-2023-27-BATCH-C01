"""Offline Module 1 audit. All prices remain as supplied."""
import argparse
import csv
import hashlib
import io
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal as D
from html import escape
from pathlib import Path

from registry import PILOT, ACTIONS

PRI, TRI = 'NIFTY500_PRI', 'NIFTY500_TRI'
START = {r[1]: r[4] for r in PILOT.values()}
START.update(dict.fromkeys([PRI, TRI], min(START.values())))
OUT = Path('data/market_intake')
REFERENCE = Path('data/market/PAYTM_monthly_NSE.csv')
STOCK = ('Symbol|Series|Date|Prev Close|Open Price|High Price|Low Price|Last Price|Close Price|'
         'Average Price|Total Traded Quantity|Turnover ₹|No. of Trades|Deliverable Qty|% Dly Qt to Traded Qty')
HEADERS = {PRI: 'Index Name|Date|Open|High|Low|Close',
           TRI: 'IndexName|Date|Total Returns Index|Net Total Return Index'}
FIELDS = 'series date symbol open high low close net_tri previous_close volume file record'
TITLE = 'AI based stock investment assessment using IPOs and Financial Report analysis'


def number(s):
    if not re.fullmatch(r'(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d+)?', s):
        raise ValueError('bad numeric field')
    return D(s.replace(',', ''))


def parse(key, row, cutoff):
    stock = key not in HEADERS
    day = datetime.strptime(row[2] if stock else row[1],
                            '%d-%b-%Y' if stock else '%d %b %Y').date().isoformat()
    if not START[key] <= day <= cutoff:
        raise ValueError('outside listing or audit window')
    symbol = key if stock else 'NIFTY 500'
    if key == 'ETERNAL' and day < ACTIONS[0]['effective_date']:
        symbol = 'ZOMATO'
    if row[0] != symbol or (stock and row[1] != 'EQ'):
        raise ValueError('symbol or series mismatch')
    values = list(map(number, row[3 if stock else 2:]))
    base = dict(series=key, date=day, symbol=symbol)
    if key == TRI:
        gross, net = values
        if min(gross, net) <= 0 or net > gross:
            raise ValueError('check gross/net index')
        return dict(base, close=gross, net_tri=net)
    if stock:
        prev, op, hi, lo, last, close, avg, qty, turnover, trades, delivered, pct = values
        if (min(prev, qty, trades, turnover) <= 0 or trades > qty or delivered > qty
                or any(x != int(x) for x in (qty, trades, delivered))
                or pct > 100
                or abs(turnover / qty - avg) > D('0.01')
                or not lo <= last <= hi or not lo <= avg <= hi):
            raise ValueError('check trading statistics')
        base.update(previous_close=prev, volume=int(qty))
        calculated = 100 * delivered / qty
        if abs(calculated - pct) > D('0.01'):
            base['_warning'] = f'reported {pct}% vs quantity ratio {calculated:.4f}%'
    else:
        op, hi, lo, close = values
    if not (0 < lo <= op <= hi and lo <= close <= hi):
        raise ValueError('invalid OHLC')
    return dict(base, open=op, high=hi, low=lo, close=close)


def unique(rows, issues):
    groups = defaultdict(list)
    for r in rows:
        groups[r['series'], r['date']].append(r)
    result = {k: {} for k in START}
    for (key, day), group in sorted(groups.items()):
        if len(group) > 1:
            conflict = len({r['_raw'] for r in group}) > 1
            issues.append((key, day, 'conflict excluded' if conflict else 'duplicate collapsed',
                           ' '.join(f"{r['file']}#{r['record']}" for r in group)))
            if conflict:
                continue
        result[key][day] = {k:v for k,v in group[0].items() if k != '_raw'}
    return result


def save(folder, name, header, rows):
    with (folder / (name + '.csv')).open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(rows)


def monthly(data, reference):
    for r in csv.DictReader(io.StringIO(reference.decode('utf-8-sig'))):
        month = r['date'][:7]
        days = [v for d,v in data.items() if d.startswith(month)]
        actual = (max(x['high'] for x in days), min(x['low'] for x in days),
                  sum(x['volume'] for x in days)) if days else (None,)*3
        expected = tuple(D(r[k]) for k in ('high','low','volume'))
        yield (month, *actual, *expected, actual == expected, r['pages'], r['source_url'])


def audit(root, cutoff='2026-12-21', out=OUT, reference=REFERENCE):
    date.fromisoformat(cutoff)
    files = sorted(root.rglob('*.csv'))
    if not files:
        raise ValueError('No market CSVs found')
    ref = reference.read_bytes()
    snapshots = out / 'snapshots'
    snapshots.mkdir(parents=True, exist_ok=True)
    manifest, issues, rows = [], [], []
    for p in files + [reference]:
        raw = p.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        dest = snapshots / (digest + '.csv')
        if not dest.exists():
            with dest.open('xb') as f:
                f.write(raw)
        if dest.read_bytes() != raw:
            raise ValueError('snapshot mismatch')
        if p == reference:
            manifest.append(('monthly_reference', str(p), digest, len(raw), '', '', ''))
            continue
        key = p.parent.name
        name = p.relative_to(root).as_posix()
        reader = csv.reader(io.StringIO(raw.decode('utf-8-sig')), strict=True)
        header = [x.strip() for x in next(reader, [])]
        if key not in START or header != HEADERS.get(key, STOCK).split('|'):
            raise ValueError('Unexpected series or schema in ' + name)
        dates = []
        count = 0
        for count, row in enumerate(reader, 1):
            try:
                if len(row) != len(header):
                    raise ValueError('wrong width')
                r = parse(key, [s.strip() for s in row], cutoff)
                if key in HEADERS and not p.stem.endswith('_' + r['date'][:4]):
                    raise ValueError('wrong index year')
            except ValueError as exc:
                issues.append((key, '', 'rejected', f'{name}#{count+1} {exc}'))
                continue
            dates.append(r['date'])
            if '_warning' in r:
                issues.append((key, r['date'], 'delivery percentage discrepancy', r.pop('_warning')))
            rows.append(dict(r, file=name, record=count+1, _raw=tuple(row)))
        if not dates or dates != sorted(dates, reverse=True):
            issues.append((key, '', 'empty or non-descending', name))
        manifest.append((key, name, digest, len(raw), count, min(dates,default=''), max(dates,default='')))
    for p, item in zip(files+[reference], manifest):
        if hashlib.sha256(p.read_bytes()).hexdigest() != item[2]:
            raise ValueError('source changed during audit')
    data = unique(rows, issues)
    calendar = sorted(set().union(*data.values()))
    summary = []
    for key, days in data.items():
        expected = {d for d in calendar if d >= START[key]} | {START[key], cutoff}
        gaps = sorted(expected - days.keys())
        issues.extend((key, d, 'absent on comparison date', '') for d in gaps)
        previous = None
        for d, r in days.items():
            if previous is not None:
                if r.get('previous_close', previous) != previous:
                    issues.append((key,d,'previous close break',f"{previous} vs {r['previous_close']}"))
                if abs(r['close'] - previous) > previous * D('0.25'):
                    issues.append((key,d,'large level break',f"{previous} to {r['close']}"))
            previous = r['close']
        summary.append((key,len(days),min(days,default=''),max(days,default=''),len(gaps)))
    checks = list(monthly(data['PAYTM'], ref))
    for row in checks:
        if not row[7]:
            issues.append(('PAYTM',row[0],'monthly mismatch','see monthly.csv'))
    folder = out / cutoff
    folder.mkdir(exist_ok=True)
    save(folder,'manifest','series file sha256 bytes rows first last',manifest)
    save(folder,'daily',FIELDS,([r.get(k) for k in FIELDS.split()] for days in data.values() for r in days.values()))
    save(folder,'coverage','series rows first last gaps',summary)
    save(folder,'issues','series date issue detail',issues)
    save(folder,'monthly','month high low volume reported_high reported_low reported_volume exact pages url',checks)
    table = ''.join('<tr>'+''.join(f'<td>{escape(str(x))}</td>' for x in row)+'</tr>' for row in summary)
    counts = Counter(x[2] for x in issues)
    (folder/'review.html').write_text(f"""<!doctype html><meta charset=utf-8><title>{TITLE}</title>
<style>body{{font:18px/1.55 system-ui;color:#123048;margin:5% auto;max-width:900px}}
td,th{{padding:10px 20px;border-bottom:1px solid #abd}}th{{background:#065857;color:white}}</style>
<small>{TITLE}</small><h1>Market data audit &middot; {cutoff}</h1>
{len(files)} supplied exports &middot; {sum(x[1] for x in summary):,} distinct series dates
<table><tr><th>Series<th>Rows<th>First<th>Last<th>Gaps</tr>{table}</table>
<p>Paytm annual reports &middot; {sum(x[7] for x in checks)} of {len(checks)} months match daily highs, lows and total volume exactly.
<a href="monthly.csv">Compare sources</a></p>
<p>Review flags &middot; {escape(str(dict(counts)))} <a href="issues.csv">Details</a></p>
Gaps use observed sessions plus listing and cutoff dates. Shared omissions may be invisible.
Export origin and corporate actions still require confirmation. Raw equity prices are unsuitable for direct comparison with total returns.
<p><a href="manifest.csv">Source hashes</a> &middot; <a href="daily.csv">Daily data</a></p>""",encoding='utf-8')
    print(summary, counts, len(checks))
    return issues


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    parser.add_argument('--cutoff', default='2026-12-21')
    args = parser.parse_args()
    audit(args.root, args.cutoff)
