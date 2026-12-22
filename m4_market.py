"""Trailing price diagnostics only. No targets, dividend assumptions or forward data."""
from datetime import date
from math import sqrt
from statistics import mean, stdev, variance, covariance

EX = '2022-11-10'
SOURCE = 'https://www.nseindia.in/companies-listing/corporate-filings-actions?symbol=NYKAA'


def price(symbol, day, raw, asof):
    if day > asof:
        raise ValueError('future quote')
    return raw / 6 if symbol == 'NYKAA' and day < EX <= asof else raw


def drawdown(levels):
    peak = levels[0]
    worst = 0
    for value in levels:
        peak = max(peak, value)
        worst = min(worst, value / peak - 1)
    return worst


def changes(levels):
    return [b/a - 1 for a,b in zip(levels, levels[1:])]


def features(book, symbol, end):
    sessions = sorted(d for d in book['NIFTY500_PRI'] if d <= end)[-64:]
    result = dict(market_date=None, close=None, pri=None, tri=None, volume=None,
                  return_21=None, pri_return_21=None, relative_21=None, sma_21=None,
                  volatility_21=None, drawdown_21=None, volume_change_21=None,
                  momentum_63=None, beta_63=None, market_issue='', total_return=None)
    if not sessions or (date.fromisoformat(end)-date.fromisoformat(sessions[-1])).days > 5:
        return dict(result, market_issue='missing or stale reference')
    last = sessions[-1]
    stock = book.get(symbol, {})
    if last not in stock or last not in book['NIFTY500_TRI']:
        return dict(result, market_issue='missing endpoint')
    result.update(market_date=last, close=stock[last]['close'], volume=stock[last]['volume'],
                  pri=book['NIFTY500_PRI'][last]['close'], tri=book['NIFTY500_TRI'][last]['close'])
    valid = []
    for day in reversed(sessions):
        if day not in stock:
            break
        valid.append(day)
    valid.reverse()
    if len(valid) < 22:
        return dict(result, market_issue='short or interrupted 21-session history')
    levels = [price(symbol,d,stock[d]['close'],last) for d in valid]
    bench = [book['NIFTY500_PRI'][d]['close'] for d in valid]
    ret = levels[-1]/levels[-22]-1
    market = bench[-1]/bench[-22]-1
    result.update(return_21=ret, pri_return_21=market, relative_21=ret-market,
                  sma_21=mean(levels[-21:]), volatility_21=stdev(changes(levels[-22:]))*sqrt(252),
                  drawdown_21=drawdown(levels[-22:]))
    reasons = []
    if len(valid) >= 42 and not (symbol=='NYKAA' and valid[-42] < EX <= last):
        volumes = [stock[d]['volume'] for d in valid[-42:]]
        if sum(volumes[:21]) > 0:
            result['volume_change_21'] = sum(volumes[21:])/sum(volumes[:21])-1
        else:
            reasons.append('zero volume base')
    else:
        reasons.append('short or bonus-crossing volume history')
    if len(valid) == 64:
        result['momentum_63'] = levels[-1]/levels[0]-1
        x = changes(bench)
        if variance(x):
            result['beta_63'] = covariance(changes(levels),x)/variance(x)
        else:
            reasons.append('constant benchmark')
    else:
        reasons.append('short or interrupted 63-session history')
    return dict(result, market_issue=' | '.join(reasons))
