"""Validate daily manual inputs and separate issuer-reported monthly market evidence."""
import json
import re
from datetime import datetime
from urllib.parse import urlsplit

import pandas as pd
from pypdf import PdfReader

from acquire import INBOX, M, ROOT, V
from download import digest
from registry import PILOT
from sources import TRI
from tables import read, write, SCHEMAS

SCHEMAS["monthly"] = "symbol date high low volume source_url file_hash pages"
OUT = ROOT / "market"


def monthly(docs):
    """Only the reported NSE columns on inspected market-data pages. No inferred close."""
    rows = []
    for year, page in [(2022, 61), (2023, 99), (2024, 89)]:
        found = docs[(docs.validation_status == "verified") &
                     docs.direct_download_url.str.endswith(f"Paytm_Annual_Report_{year}.pdf")]
        if found.empty:
            continue
        d = found.iloc[0]
        pdf = ROOT.parent / d.local_file_path
        if digest(pdf.read_bytes()) != d.file_hash:
            raise ValueError("Changed annual report")
        text = PdfReader(pdf).pages[page-1].extract_text()
        if "Month BSE NSE" not in text or "Stock Market Data" not in text:
            raise ValueError("Review table header")
        n = 0
        for line in text.split("Performance of")[0].splitlines():
            parts = line.replace(",", "").split()
            if len(parts) != 7 or not re.fullmatch(r"[A-Z][a-z]{2}-\d\d", parts[0]):
                continue
            high, low, volume = float(parts[4]), float(parts[5]), int(parts[6])
            if not high >= low > 0 or volume < 0:
                raise ValueError("Invalid high, low or volume")
            month = datetime.strptime(parts[0], "%b-%y")
            rows.append(dict(symbol="PAYTM", date=month, high=high, low=low, volume=volume,
                             source_url=d.direct_download_url, file_hash=d.file_hash, pages=page))
            n += 1
        if n != (5 if year == 2022 else 12):
            raise ValueError(f"Review monthly count for {year}")
    return write(OUT, "monthly", rows, "PAYTM_monthly_NSE.csv")


def validate_daily(frame, symbol):
    required = ["tri"] if symbol == "NIFTY500_TRI" else ["open", "high", "low", "close", "volume"]
    if frame.empty or frame[required + ["date","source_url"]].isna().any().any():
        raise ValueError("Incomplete daily data")
    if frame.date.duplicated().any() or (frame.date > pd.Timestamp("2026-12-21")).any():
        raise ValueError("Duplicate or future date")
    if not all(urlsplit(x).hostname and x.startswith("https://") for x in frame.source_url):
        raise ValueError("Missing provenance")
    if (frame[required] < 0).any().any() or (frame[[c for c in required if c!="volume"]] == 0).any().any():
        raise ValueError("Invalid levels")
    if symbol != "NIFTY500_TRI":
        start = next(c[4] for c in PILOT.values() if c[1] == symbol)
        if not frame.symbol.eq(symbol).fillna(False).all() or (frame.date < pd.Timestamp(start)).any():
            raise ValueError("Wrong instrument or prelisting date")
        if (frame.high < frame[["open","close","low"]].max(axis=1)).any() or (
                frame.low > frame[["open","close"]].min(axis=1)).any():
            raise ValueError("Invalid OHLC")
        if (frame.adjusted_close.dropna() <= 0).any():
            raise ValueError("Invalid adjusted close")


def main():
    docs = read(M/"documents_index.csv", "documents_index")
    monthly_data = monthly(docs)
    print(monthly_data.iloc[[0,-1], :5] if len(monthly_data) else "No monthly evidence")
    summary = []
    for symbol in [v[1] for v in PILOT.values()] + ["NIFTY500_TRI"]:
        name = "benchmark" if symbol == "NIFTY500_TRI" else "prices"
        path = INBOX / (symbol + ".csv")
        rec = dict(symbol=symbol, rows=0, status="Daily history missing",
                   source_url=TRI if name=="benchmark" else "https://www.nseindia.com/")
        if path.exists():
            df = read(path, name).sort_values("date")
            validate_daily(df, symbol)
            write(OUT, name, df, path.name)
            rec.update(rows=len(df), start=df.date.min(), end=df.date.max(),
                       source_url=df.source_url.iloc[0], status="Structure checked. Review source, sessions and adjustment basis")
            (OUT / (symbol + ".json")).write_text(json.dumps({"sha256": digest(path.read_bytes())}), "utf8")
        summary.append(rec)
    write(V, "market_coverage", summary)


if __name__ == "__main__":
    main()
