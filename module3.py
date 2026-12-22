"""Build descriptive Module 3 artifacts. The predictive pipeline must fit TF-IDF anew."""
import argparse
from collections import Counter
import csv
import json
import time
from pathlib import Path

from finbert_cpu import Finbert,aggregate
from nlp_assets import OUT,LM,MODEL,ASSETS,lexicon,sha
from nlp_inputs import inputs,key,KINDS,read
from nlp_text import risks,dictionary,keywords,RISK


def save(name,rows,fields=None):
    with (OUT/(name+".csv")).open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def features(meta,items,results,words):
    text="\n".join(r["text"] for r in items)
    f=aggregate(results)
    f.update(passages=len(items),sections="|".join(sorted({r["section"] for r in items})),
             pages_used=len(set(r["page"] for r in items)),missing_text=not items,
             missing_finbert=not results,missing_dictionary=not (items and words))
    for k,v in dictionary(text,words or {}).items():
        f["lm_"+k if not k.startswith("lm_") else k]=v if (items and words) or k=="tokens" else None
    for name,matches in risks(text).items():
        f["mentions_"+name]=len(matches) if items else None
    return dict(**meta,**f)


def run(cap=8,limit=192,batch=4,threads=4):
    start=time.perf_counter()
    OUT.mkdir(parents=True,exist_ok=True)
    issues=[]
    words=lexicon() if LM.exists() else None
    model=None
    if (OUT/"smoke.json").exists() and (ASSETS/"checkpoint.json").exists():
        smoke=json.loads((OUT/"smoke.json").read_text("utf8"))
        model=Finbert(limit,batch,threads)
        if not smoke["rows"] or smoke["revision"]!=model.revision or smoke["device"]!="cpu":
            raise ValueError("Run nlp_inputs.py first")
    if not model:issues.append({"document_id":"","reason":"FinBERT unavailable or no verified smoke run"})
    if not words:issues.append({"document_id":"","reason":"LM dictionary unavailable"})
    all_items=[]
    coverage=[]
    docs=[]
    signals=[]
    dict_rows=[]
    chunks=[]
    evidence=[]
    for meta,items,status in inputs(cap):
        coverage.append(status)
        doc=meta["document_id"]
        if status["reason"]:issues.append(dict(document_id=doc,reason=status["reason"]))
        if meta["document_type"] not in KINDS or status["reason"]=="duplicate or alternate version":
            continue
        if not meta["publication_date"]:issues.append(dict(document_id=doc,reason="unresolved publication date"))
        if status["ocr_sparse_held"]:
            issues.append(dict(document_id=doc,reason="OCR or sparse narrative held for review"))
        evidence.append(meta)
        batch_rows=[]
        token_ids=[]
        for item in items:
            all_items.append(item)
            base={k:item[k] for k in ("passage_id","document_id","page","section")}
            if words:
                dict_rows.append(dict(**base,**dictionary(item["text"],words)))
            for category,matches in risks(item["text"]).items():
                if matches:
                    signals.append(dict(**base,category=category,count=len(matches),matches="|".join(matches)))
            if model:
                for i,(text,ids) in enumerate(model.chunks(item["text"])):
                    batch_rows.append(dict(**base,chunk_id=key(item["passage_id"],i,text),text=text,
                        token_count=len(ids)-model.tokenizer.num_special_tokens_to_add(False),
                        model=MODEL,revision=model.revision))
                    token_ids.append(ids)
        if model:
            for rec,value in zip(batch_rows,model.predict(token_ids),strict=True):
                rec.update(value)
                chunks.append(rec)
        docs.append(features(meta,items,batch_rows,words))
    if not all_items:raise ValueError("No eligible text")
    corpus={d["document_id"]:[] for d in docs}
    for item in all_items:corpus[item["document_id"]].append(item["text"])
    corpus={k:"\n".join(v) for k,v in corpus.items() if v}
    terms=[dict(document_id=doc,term=t,weight=w,scope="demonstration only")
           for doc,top in zip(corpus,keywords(list(corpus.values())),strict=True) for t,w in top]
    save("passages",all_items)
    save("coverage",coverage)
    save("provenance",evidence)
    save("issues",issues,["document_id","reason"])
    save("risk_indicators",signals,["passage_id","document_id","page","section","category","count","matches"])
    save("dictionary",dict_rows,["passage_id","document_id","page","section",*dictionary("",{}).keys()])
    save("tfidf_demo",terms,["document_id","term","weight","scope"])
    save("finbert",chunks,"passage_id document_id page section chunk_id text token_count model revision positive negative neutral label".split())
    save("document_features",docs)
    save("period_features",[d for d in docs if d["document_type"]!="prospectus"],list(docs[0]))
    save("ipo_features",[d for d in docs if d["document_type"]=="prospectus"],list(docs[0]))
    checked=[]
    for example in read(Path("nlp_review_sample.csv")):
        passage=next((x for x in all_items if x["passage_id"].startswith(example["passage_prefix"])),None)
        if passage:
            pid=passage["passage_id"]
            checked.append(dict(**example,passage_id=pid,document_id=passage["document_id"],page=passage["page"],
                                text=passage["text"],finbert_labels="|".join(x["label"] for x in chunks if x["passage_id"]==pid)))
    save("manual_inspection",checked,["passage_prefix","reading","comment","passage_id","document_id","page","text","finbert_labels"])
    stats=dict(inventory=len(coverage),documents_with_text=len(corpus),unique_passages=len({r["content_id"] for r in all_items}),
               inspected_examples=len(checked),
               eligible_documents=len(docs),pages=sum(d["pages_used"] for d in docs),
               inspected_pages=sum(c["pages"] for c in coverage if c["reason"] not in ("duplicate or alternate version","draft or RHP excluded")),
               sections=dict(Counter(r["section"] for r in all_items)),
               passages=len(all_items),chunks=len(chunks),labels=dict(Counter(c["label"] for c in chunks)),
               wordpieces=sum(c["token_count"] for c in chunks),lexicon_sha256=sha(LM) if words else None,
               model_revision=model.revision if model else None,lexicon_entries=len(words) if words else None,
               cap=cap,limit=limit,batch=batch,threads=threads,missing_dates=sum(not d["publication_date"] for d in docs))
    from nlp_report import publish
    publish(docs,all_items,chunks,terms,signals,stats)
    (OUT/"validation.json").write_text(json.dumps(stats,indent=2),"utf8")
    import psutil
    timing=dict(seconds=round(time.perf_counter()-start,2),cache_hits=model.hits if model else 0,
                peak_mib=round(getattr(psutil.Process().memory_info(),"peak_wset",psutil.Process().memory_info().rss)/2**20,1))
    (OUT/"last_run.json").write_text(json.dumps(timing),"utf8")
    print(stats,timing)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name,default in [("cap",8),("limit",192),("batch",4),("threads",4)]:
        parser.add_argument("--"+name,type=int,default=default)
    run(**vars(parser.parse_args()))
