"""Offline unit fixtures and read-only integration tests for the M3 evidence."""
from pathlib import Path
import json
import pytest

import finbert_cpu
from finbert_cpu import Finbert,aggregate,probabilities,split_ids
from module3 import features
from nlp_assets import OUT,LM,lexicon
from nlp_inputs import inputs,period_key,read
from nlp_text import clean,dictionary,keywords,risks,select


def test_language():
    assert clean("  We will not  dis-\ncontinue ₹20.5 million.\nPage 8\n  12%")=="We will not discontinue ₹20.5 million. 12%"
    assert clean("")==""
    assert risks("We rely on third parties and may not receive payments.")["uncertainty"]
    assert risks("Regulatory action could disrupt operations.")["operational"]


def test_empty_missing():
    assert select([],"annual",{})[0]==[]
    row=features({},[],[],{})
    assert row["lm_positive"] is None and row["mean_negative"] is None
    assert row["missing_finbert"] and row["mentions_legal"] is None


def test_duplicate_and_table():
    text="We may face substantial losses if payment services are interrupted by external service providers."
    p=dict(page=1,text=text,section="risk",ocr_used=False,status="text_layer")
    items,stats=select([p,dict(p,page=2),dict(p,page=3,text="Revenue 1 2 3 4")],"prospectus",
                       {1:{"risk"},2:{"risk"},3:{"risk"}})
    assert len(items)==1 and stats["duplicates"]==1


def test_lm():
    counts=dictionary("Loss and profit. Loss.",{"loss":["negative"],"profit":["positive"]})
    assert counts["negative"]==2 and counts["tokens"]==4 and counts["lm_polarity"]==-.25
    if LM.exists():
        words=lexicon()
        assert "negative" in words["loss"] and "positive" in words["profitable"]


def test_tfidf():
    assert keywords([])==[]
    assert keywords(["Growth opportunity","payment growth"])==keywords(["Growth opportunity","payment growth"])


def test_split():
    ids=list(range(615))
    parts=split_ids(ids,126)
    assert max(map(len,parts))==126 and sum(parts,[])==ids
    with pytest.raises(ValueError):split_ids(ids,0)


def test_label_mapping():
    mapped=probabilities({"0":"neutral","1":"positive","2":"negative"},[.25,.65,.1])
    assert mapped["label"]=="positive" and mapped["positive"]==.65
    with pytest.raises(ValueError):probabilities({"0":"other"},[1.])


@pytest.mark.parametrize("bad",[[1,1,0],[1.2,-.2,0],[float("nan"),.5,.5]])
def test_bad_probabilities(bad):
    with pytest.raises(ValueError):probabilities({0:"negative",1:"neutral",2:"positive"},bad)


def test_means():
    mapping={0:"negative",1:"neutral",2:"positive"}
    a=aggregate([probabilities(mapping,[.1,.2,.7]),probabilities(mapping,[.4,.5,.1])])
    assert a["mean_positive"]==pytest.approx(.4) and a["neutral_share"]==.5
    assert a["polarity"]==pytest.approx(.15)


def test_cache(tmp_path):
    f=Finbert.__new__(Finbert)
    f.batch=2
    f.revision="synthetic"
    f.mapping={0:"positive",1:"negative",2:"neutral"}
    f.cache=tmp_path
    f.hits=0
    f.infer=lambda seq:[probabilities(f.mapping,[.2,.2,.6]) for _ in seq]
    first=f.predict([[11],[12]])
    f.infer=lambda seq:pytest.fail("cache miss")
    assert f.predict([[11],[12]])==first and f.hits==2


def test_vintage():
    r=dict(company_id="fixture",document_type="annual",period_end="2026-03-31",document_id="v1")
    assert len({period_key(r),period_key(dict(r,document_type="quarterly")),period_key(dict(r,document_id="v2"))})==3


def test_evidence():
    docs={r["document_id"]:r for r in read(OUT/"provenance.csv")}
    actual=read(OUT/"passages.csv")
    assert actual and len({r["passage_id"] for r in actual})==len(actual)
    for meta,items,_ in inputs():
        if meta["document_id"] not in docs:continue
        d=docs[meta["document_id"]]
        assert d["publication_date"]==meta["publication_date"]
        assert d["predictive_clearance"]=="False" and d["file_hash"]==meta["file_hash"]
        assert all(x["document_id"]==meta["document_id"] for x in items)
    assert all(docs[r["document_id"]]["document_type"]!="prospectus" for r in read(OUT/"period_features.csv"))
    for r in read(OUT/"finbert.csv"):
        assert sum(float(r[k]) for k in ["positive","negative","neutral"])==pytest.approx(1,abs=1e-5)


def test_actual_cpu_artifacts():
    smoke=json.loads((OUT/"smoke.json").read_text("utf8"))
    assert smoke["device"]=="cpu" and smoke["model"]=="ProsusAI/finbert"
    assert smoke["labels"]=={"0":"positive","1":"negative","2":"neutral"}
    stats=json.loads((OUT/"validation.json").read_text("utf8"))
    rows=read(OUT/"finbert.csv")
    assert len(rows)==stats["chunks"]>0
    assert all(0<int(r["token_count"])<=stats["limit"]-2 for r in rows)
    assert all(r["revision"]==smoke["revision"] for r in rows)
    assert {r["passage_id"] for r in rows}=={r["passage_id"] for r in read(OUT/"passages.csv")}
    assert all(r["label"]==max(("positive","negative","neutral"),key=lambda k:float(r[k])) for r in rows)
    for r in smoke["rows"]:
        match=next(x for x in rows if x["document_id"]==r["document_id"] and x["text"]==r["text"])
        assert float(match["negative"])==pytest.approx(r["negative"],abs=1e-4)
