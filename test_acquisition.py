"""Synthetic unit cases stay in pytest temp directories. Real audit is opt-in by file presence."""
from pathlib import Path

import pandas as pd
import pytest

from acquire import M, periods, unique_verified, validate_pdf, validate_registry
from download import digest, fetch
from market import validate_daily
from registry import companies
from tables import read, typed, write


def test_round_trip(tmp_path):
    df = write(tmp_path, "companies", [{"bse_scrip_code": "001234"}])
    df.loc[0, "sector"] = "synthetic"
    df.loc[0, "issue_price"] = 12.5
    saved = write(tmp_path, "companies", df)
    assert saved.bse_scrip_code[0] == "001234"
    assert str(saved.issue_price.dtype) == "Float64"


def test_registry():
    df = typed("companies", list(companies()))
    validate_registry(df)
    df.loc[0, "isin"] = pd.NA
    with pytest.raises(ValueError):
        validate_registry(df)


def test_periods():
    assert [len(periods(k)) for k in ("pa","ny","sw","et")] == [20,20,8,21]
    assert periods("pa")[0] == pd.Timestamp("2021-12-31")


@pytest.mark.parametrize("url", ["ftp://invalid", "https://", "javascript:void(0)"])
def test_url(url):
    with pytest.raises(ValueError):
        fetch(url, "pdf")


@pytest.mark.parametrize("mime,blob", [("text/html", b"%PDF-x%%EOF"), ("application/pdf", b"broken")])
def test_invalid_pdf(tmp_path, mime, blob):
    p = tmp_path/"invalid.pdf"
    p.write_bytes(blob)
    with pytest.raises(ValueError):
        validate_pdf(p,mime,digest(blob),"pa","prospectus",None)


def test_duplicate():
    item = dict(validation_status="verified", company_id="pa", document_type="prospectus", file_hash="fixture")
    other = item.copy()
    assert len(unique_verified([item,other])) == 1
    assert other["validation_status"] == "duplicate"


def test_market():
    df = typed("prices",[dict(symbol="PAYTM", date="2024-02-01", open=3, high=4, low=2, close=3,
                             volume=10, source_url="https://example.org/")])
    validate_daily(df,"PAYTM")
    df.loc[0,"close"] = 5
    with pytest.raises(ValueError):
        validate_daily(df,"PAYTM")
    idx = typed("benchmark",[dict(date="2024-02-01",tri=100,source_url="https://example.org/")])
    validate_daily(idx,"NIFTY500_TRI")
    with pytest.raises(ValueError):
        validate_daily(pd.concat([idx,idx]),"NIFTY500_TRI")


@pytest.mark.skipif(not (M/"documents_index.csv").exists(), reason="No acquisition yet")
def test_real_manifest():
    df = read(M/"documents_index.csv","documents_index")
    good = df[df.validation_status=="verified"]
    assert good.file_hash.is_unique and len(good)>0
    for row in good.itertuples():
        blob = Path(row.local_file_path).read_bytes()
        assert digest(blob) == row.file_hash and len(blob) == row.file_size
    cal = read(M/"financial_calendar.csv","financial_calendar")
    assert not cal.duplicated(["company_id","period_end"]).any()
    assert cal.available.sum() == len(good[good.document_type=="quarterly"])
    assert (cal.publication_date.dropna() >= cal.period_end[cal.publication_date.notna()]).all()


def test_manual_provenance(tmp_path, monkeypatch):
    import acquire
    monkeypatch.setattr(acquire, "INBOX", tmp_path)
    monkeypatch.setattr(acquire, "ROOT", tmp_path)
    path = tmp_path / "pa" / "2024-03-31.pdf"
    path.parent.mkdir()
    path.write_bytes(b"invalid synthetic file")
    day = pd.Timestamp("2024-03-31")
    assert acquire.manual("pa","quarterly",day,path.name) is None
    path.with_suffix(".json").write_text('{"source_page_url":"https://example.org/", "source_organization":"synthetic"}')
    result = acquire.manual("pa","quarterly",day,path.name)
    assert result["validation_status"] == "review"
    assert path.read_bytes() == b"invalid synthetic file"


def test_cached_acquisition(tmp_path, monkeypatch):
    import download
    monkeypatch.setattr(download, "ROOT", tmp_path)
    monkeypatch.setattr(download, "LOG", tmp_path/"no-log")
    monkeypatch.setattr(download.time, "sleep", lambda _: None)
    calls = []

    class Response:
        status_code = 200
        headers = {"Content-Type":"application/pdf"}
        url = "https://example.org/"

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def raise_for_status(self):
            pass

        def iter_content(self, size):
            yield b"synthetic bytes"

    def simulate(*args, **kwargs):
        calls.append(args)
        return Response()

    monkeypatch.setattr(download.requests,"get",simulate)
    first = fetch(Response.url,"pdf")
    assert first == fetch(Response.url,"pdf")
    assert len(calls) == 1
