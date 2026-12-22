"""Build a bounded, attributable M3 input without reopening the source PDFs."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import hashlib
from nlp_text import select

BASE=Path("data/module2")
KINDS={"annual","quarterly","prospectus"}


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def key(*values):
    return hashlib.sha256(json.dumps(values,ensure_ascii=False).encode()).hexdigest()


def period_key(row):
    # A period release remains separate even on revision or annual/quarter date collisions.
    return key(row["company_id"],row["document_type"],row["period_end"],row["document_id"])


def metadata(row):
    fields="document_id company_id document_type file_hash source_page_url direct_download_url local_file_path financial_year quarter period_start period_end publication_date publication_timestamp validation_status".split()
    meta={k:row[k] for k in fields}
    meta["period_id"]=period_key(meta)
    meta["date_status"]="date recorded; verify dissemination" if row["publication_date"] else "unresolved"
    meta["predictive_clearance"]=False
    return meta


def inputs(cap=8):
    registry={r["document_id"]:r for r in read(Path("data/manifests/documents_index.csv"))}
    idx=defaultdict(lambda:defaultdict(set))
    for row in read(BASE/"ipo_disclosures.csv"):
        idx[row["document_id"]][int(row["page"])].add(row["section"])
    coverage=read(BASE/"coverage.csv")
    coverage.sort(key=lambda d:(d["company_id"]!="pa",d["document_type"]!="prospectus"))
    used=set()
    for d in coverage:
        doc=d["document_id"]
        r=registry[doc]
        meta=metadata(r)
        kind=d["document_type"]
        if d["file_hash"]!=r["file_hash"] or r["validation_status"]!="verified":
            raise ValueError("Unverified or changed source "+doc)
        reason=""
        if d["role"]!="primary" or r["file_hash"] in used:
            reason="duplicate or alternate version"
        elif kind not in KINDS:
            reason="draft or RHP excluded"
        items=[]
        stats={}
        if not reason:
            used.add(r["file_hash"])
            with (BASE/"documents"/doc/"clean.jsonl").open(encoding="utf8") as f:
                pages=[json.loads(line) for line in f]
            if len(pages)!=int(r["pages"]) or any(p["document_id"]!=doc or p["page"]!=n for n,p in enumerate(pages,1)):
                raise ValueError("M2 page provenance mismatch")
            items,stats=select(pages,kind,idx[doc],min(4,cap) if kind=="quarterly" else cap)
            for item in items:
                item.update(passage_id=key(doc,item["page"],item["original"]),document_id=doc,
                            content_id=key(item["text"]))
                if item["original"] not in pages[item["page"]-1]["text"]:
                    raise ValueError("Untraceable evidence span")
            if not items:
                reason="insufficient eligible narrative"
        yield meta,items,dict(document_id=doc,company_id=r["company_id"],document_type=kind,
            pages=int(r["pages"]),eligible_pages=stats.get("eligible_pages",0),
            ocr_sparse_held=stats.get("held_ocr_or_sparse",0),duplicates=stats.get("duplicates",0),
            candidates=stats.get("candidates",0),selected=len(items),reason=reason)


def smoke(model):
    """Use actual Paytm prospectus sentences, without a prediction cache."""
    meta,items,_=next(x for x in inputs() if x[0]["company_id"]=="pa" and x[0]["document_type"]=="prospectus")
    passages=[]
    for item in items[:2]:
        text,ids=next(model.chunks(item["text"]))
        prediction=model.infer([ids])[0]
        passages.append(dict(**meta,page=item["page"],section=item["section"],text=text,**prediction))
    if not passages:raise ValueError("No usable smoke-test passage")
    return passages


if __name__=="__main__":
    from finbert_cpu import Finbert
    from nlp_assets import OUT,MODEL
    model=Finbert()
    result=dict(model=MODEL,revision=model.revision,labels=model.mapping,device=str(model.model.device),rows=smoke(model))
    (OUT/"smoke.json").write_text(json.dumps(result,indent=2),"utf8")
    print(json.dumps(result)[:1800])
