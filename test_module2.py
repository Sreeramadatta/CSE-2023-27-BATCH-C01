"""M2 parser edge cases and local, read-only integration checks."""
import csv
import json
from decimal import Decimal
from pathlib import Path

import pytest

from evidence import validate_sample
from module2 import OUT, heading, manifest, selected
from statement_rows import amount, column_roles, first_value, context, parse_rows


@pytest.mark.parametrize("token,unit,expected", [
    ("1,23,456","rupees","123456"),("(1,226)","crores","-12260000000"),
    ("−2","million","-2000000"),("0","lakh","0"),("2.5","lakhs","250000"),
    ("3.52","INR","3.52"),("1","thousands","1000")])
def test_conversion(token,unit,expected):
    assert amount(token,unit)==Decimal(expected)


def test_missing_and_ambiguity():
    assert amount("-","INR") is None
    assert first_value(["2.648","2.448"],"crores",False)[0] is None
    assert first_value(["3","4"],"",False)[0] is None
    for s in ["2 830","1,2","5.0%","(123","12-"]:
        with pytest.raises(ValueError):
            amount(s,"million")


def test_period_roles():
    row=dict(document_type="quarterly",period_end="2026-09-30")
    lines=["Unaudited Consolidated financial results for the quarter ended September 30, 2026",
           "INR crores","September 30, 2026 June 30, 2026 September 30, 2025 September 30, 2026 September 30, 2025 March 31, 2026"]
    assert context(lines,"income",row)==("consolidated","crores","quarter")
    cols=column_roles(lines,"income",row,"quarter")
    assert [c["duration"] for c in cols]==["quarter"]*3+["half_year"]*2+["year"]
    assert [c["role"] for c in cols]==["current","comparative","comparative","current","comparative","comparative"]
    row["period_end"]="2026-06-30"
    assert context(lines,"income",row)[2]=="unknown"
    assert context(["Standalone consolidated"],"balance",row)[0]=="unknown"


def test_labels_and_disclosures():
    assert heading(["SECTION II - RISK FACTORS"])=="risk"
    assert heading(["OUR BUSINESS"])=="business"
    assert not list(parse_rows(["Total equity and liabilities 12 10"],"balance"))
    assert not list(parse_rows(["Profit before exceptional items and tax 1 2"],"income"))
    assert list(parse_rows(["Loss before tax (120) 50"],"income"))[0][1]=="profit_before_tax"


def test_versions():
    r=dict(company_id="synthetic",document_type="prospectus",file_hash="a")
    q=dict(r,document_type="quarterly",file_hash="c")
    rows=[r,r,dict(r,file_hash="b"),q,dict(q,file_hash="d")]
    assert [role for _,role in selected(rows)]==["primary","duplicate bytes","additional offer copy for review","primary","primary"]


def load(name):
    with (OUT/(name+".csv")).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def test_outputs():
    docs={r["document_id"]:r for r in manifest()}
    checked=load("verified_metrics")
    assert checked and validate_sample(checked)["total_income"]>=20
    assert all(r["status"].startswith("visual") for r in checked)
    for r in load("financial_metrics"):
        doc=docs[r["document_id"]]
        for key in ("direct_download_url","file_hash","publication_date","company_id"):
            assert r[key]==doc[key]
        assert 1<=int(r["page"])<=int(doc["pages"])
        assert amount(r["original_value"],r["original_unit"])==Decimal(r["normalized_value"])
        if r["document_type"]=="prospectus":
            assert r["restated"]=="True"
    coverage=load("coverage")
    assert len(coverage)==len(docs)
    for r in coverage:
        folder=OUT/"documents"/r["document_id"]
        with (folder/"clean.jsonl").open(encoding="utf8") as f:
            assert sum(1 for _ in f)==int(docs[r["document_id"]]["pages"])
    assert json.loads((OUT/"validation.json").read_text())["unmatched_checks"]==0
