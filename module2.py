"""Produce incremental, provenance-linked extraction evidence from verified M1 files."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from pdf_pages import IPO, OUT, manifest, prepare
from sparse_pages import page_key
from statement_rows import DATE, LABELS, METRICS, amount, classify, context, first_value, parse_rows, column_roles

HEADINGS = {
    "risk": r"risk factors",
    "objects": r"objects of the (?:offer|issue)",
    "use_of_proceeds": r"(?:use|utilisation|utilization|deployment) of (?:the )?(?:net )?proceeds",
    "business": r"our business|business overview",
    "financial": r"(?:summary of |restated consolidated )?financial information|restated financial statements",
    "other": r"the offer|capital structure|basis for (?:the )?offer price|industry overview|"
             r"key (?:industry )?regulations.*|history and certain corporate matters|our management|"
             r"management.s discussion and analysis.*|legal and other information|offer information|"
             r"introduction|summary of (?:the )?offer document|particulars of the offer",
}
FIELDS = "document_id company_id document_type file_hash source_page_url direct_download_url publication_date publication_timestamp local_file_path".split()


def heading(lines):
    for line in lines[:9]:
        if line != line.upper() and not line.upper().startswith("SECTION "):
            continue
        title = re.sub(r"^SECTION\s+[IVX]+\s*[:–—-]?\s*","",line.upper()).strip()
        for name, pattern in HEADINGS.items():
            if re.fullmatch(pattern,title,re.I):
                return name
        if line.startswith("SECTION "):
            return "other"
    return ""


def read_checks():
    with open("page_checks.csv",encoding="utf-8-sig") as source:
        checks = {}
        for c in csv.DictReader(source):
            key = (c["file_hash"],int(c["page"]),c["metric"])
            if key in checks:
                raise ValueError("Duplicate page check")
            checks[key] = c
        return checks


def write_csv(name, rows, fields=None):
    with (OUT/(name+".csv")).open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def file_identity(row):
    return {k:row[k] for k in FIELDS}


def selected(rows):
    """Deduplicate bytes. Preserve revisions, excluding only alternate copies of the same offer."""
    hashes, offers = set(), set()
    for row in rows:
        key = (row["company_id"], row["document_type"])
        if row["file_hash"] in hashes:
            yield row, "duplicate bytes"
            continue
        hashes.add(row["file_hash"])
        if key[1] in IPO and key in offers:
            yield row, "additional offer copy for review"
            continue
        offers.add(key)
        yield row, "primary"


def analyze(row, checks):
    path = prepare(row)
    root = OUT/"documents"/row["document_id"]
    root.mkdir(parents=True, exist_ok=True)
    version = hashlib.sha256(Path(__file__).read_bytes()+Path("statement_rows.py").read_bytes())
    version.update(json.dumps(row,sort_keys=True).encode())
    version.update(str(path.name).encode())
    version.update(str([c for k,c in checks.items() if k[0]==row["file_hash"]]).encode())
    for f in sorted((OUT/"ocr").glob(row["file_hash"]+"-*.txt")):
        version.update(f.name.encode()+f.read_bytes())
    cache = root/"summary.json"
    if cache.exists() and all((root/name).exists() for name in ["clean.jsonl","tables.jsonl","sections.json"]):
        summary = json.loads(cache.read_text("utf8"))
        if summary["version"]==version.hexdigest():
            return summary, True

    with path.open(encoding="utf8") as f:
        pages = [json.loads(x) for x in f]
    if len(pages)!=int(row["pages"]):
        raise ValueError("Page cache count differs from manifest")
    edges = Counter(x for p in pages for x in set(p["lines"][:2]+p["lines"][-2:]) if len(x)<70)
    src = file_identity(row)
    issues, metrics, disclosures, sections = [], [], [], []
    section = "other"
    ntables = ocr = 0
    with (root/"clean.jsonl").open("w",encoding="utf8") as clean, (root/"tables.jsonl").open("w",encoding="utf8") as tables:
        for page in pages:
            n = page["page"]
            lines = page["lines"]
            key = page_key(row,n).with_suffix(".txt")
            used = key.exists() and page["status"]!="text_layer"
            if used:
                ocr += 1
                lines = key.read_text("utf-8-sig").splitlines() or lines
            if page["status"]!="text_layer":
                issues.append([n, "Windows OCR review" if used else page["status"]+" low or no text"])
            text = "\n".join(x.strip() for i,x in enumerate(lines)
                             if not ((i<2 or i>=len(lines)-2) and edges[x]>=max(4,len(pages)//3)
                                     and not re.search(r"\d|million|crore|statement",x,re.I)))
            doc_type=row["document_type"]
            h=heading(lines) if doc_type in IPO else ""
            if h:
                section=h
            kind=classify(lines)
            reviews={k[2]:c for k,c in checks.items() if k[:2]==(row["file_hash"],n)}
            if reviews:
                kinds={group for group in LABELS if set(reviews).intersection(LABELS[group])}
                if len(kinds)!=1 or (kind and kind not in kinds):
                    raise ValueError("Conflicting reviewed table type")
                kind=kinds.pop()
            if doc_type not in IPO:
                section=kind or ("notes" if re.search(r"\bnotes to\b",text[:320],re.I) else "other")
            tags = [section]
            if doc_type in IPO and re.search(r"\b(?:use of|utili[sz]\w*|deployment of|total)\s+(?:the )?net proceeds\b",text,re.I):
                tags.append("use_of_proceeds")
            if kind and doc_type in IPO:
                tags.append("financial")
            if not sections or sections[-1]["section"]!=section:
                sections.append(dict(section=section,first_page=n,last_page=n))
            sections[-1]["last_page"]=n
            data = dict(document_id=row["document_id"],page=n,section=section,ocr_used=used,
                        status=page["status"],text=text)
            clean.write(json.dumps(data,ensure_ascii=False)+"\n")
            if doc_type in IPO:
                for tag in dict.fromkeys(tags):
                    if tag!="other" and text:
                        disclosures.append(dict(page=n,section=tag,ocr_used=used,excerpt=text[:500]))
            if not kind:
                continue
            scope, unit, duration = context(lines,kind,row)
            matches=list(parse_rows(lines,kind))
            if reviews:
                missing=reviews.keys()-{m[1] for m in matches}
                matches.extend((0,m,"visual reading",[]) for m in sorted(missing))
            if not matches:
                issues.append([n,"possible table without mapped rows"])
                continue
            ntables+=1
            columns=column_roles(lines,kind,row,duration)
            table=dict(**src,page=n,kind=kind,scope=scope,unit=unit,duration=duration,columns=columns,
                       ocr_used=used,lines=lines,matched_rows=matches)
            tables.write(json.dumps(table,ensure_ascii=False)+"\n")
            header=" ".join(lines[:13])
            headers=max((len(DATE.findall(x)) for x in lines[:16]),default=0)
            seen=set()
            for line,metric,label,cells in matches:
                if metric in seen:
                    issues.append([n,metric+" repeated label"])
                    continue
                seen.add(metric)
                eps=metric.startswith("eps_")
                note = doc_type=="annual" and len(cells)==3 and cells[0].isdigit() and re.search(r"\bnotes?\b",header,re.I)
                tokens=cells[1:] if note else cells
                expected = 2 if doc_type=="annual" or kind!="income" else headers
                value, result=first_value(tokens,unit,eps) if tokens else (None,"no parse")
                if (doc_type in IPO or duration=="unknown" or scope=="unknown" or used or
                        expected<2 or len(tokens)!=expected or headers!=expected or not columns or
                        columns[0]["role"]!="current" or columns[0]["duration"]!=duration):
                    value,result=None,"unresolved header, period or column count"
                if doc_type=="quarterly" and kind=="income" and expected not in (4,5,6):
                    value,result=None,"unrecognized quarter layout"
                original=tokens[0] if tokens else ""
                end=row["period_end"]
                printed_unit="INR" if eps else unit
                check=checks.get((row["file_hash"],n,metric))
                method="text candidate"
                if check:
                    if scope not in (check["scope"],"unknown") or (end and end!=check["period_end"]):
                        raise ValueError("Check conflicts with statement context")
                    printed_unit=check["unit"]
                    original=check["printed"]
                    end=check["period_end"]
                    duration=check["duration"]
                    actual=amount(original,printed_unit)
                    method="visual match" if actual==value else "visual transcription"
                    value=actual
                if value is None:
                    issues.append([n,metric+": "+result])
                    continue
                metrics.append(dict(page=n,line=line or "",statement=kind,metric=metric,scope=check["scope"] if check else scope,
                                    duration=duration,period_end=end,period_role="pre-IPO restated" if doc_type in IPO else "current",
                                    original_label=label,source_line=lines[line-1] if line else "",original_value=original,
                                    original_unit=printed_unit,normalized_value=str(value),
                                    normalized_unit="INR/share" if eps else "INR",status=method,
                                    audit_signal="unaudited" if "unaudited" in header.lower() else "see source",
                                    restated=bool(re.search("restated",header,re.I)),ocr_used=used,
                                    reviewer=check["reviewer"] if check else "",reviewed_at=check["reviewed_at"] if check else ""))
    (root/"sections.json").write_text(json.dumps(sections,indent=2),"utf8")
    out=dict(version=version.hexdigest(),pages=len(pages),ocr=ocr,tables=ntables,issues=issues,
             disclosures=disclosures,metrics=metrics,raw=path.as_posix())
    cache.write_text(json.dumps(out),"utf8")
    return out,False


def main():
    checks=read_checks()
    metrics, coverage, issues, disclosures=[],[],[],[]
    hits=0
    for row,role in selected(manifest()):
        doc,cached=analyze(row,checks)
        hits+=cached
        src=file_identity(row)
        primary=role=="primary"
        if primary:
            metrics.extend(dict(**src,**m) for m in doc["metrics"])
            disclosures.extend(dict(**src,**m) for m in doc["disclosures"])
        issues.extend(dict(document_id=row["document_id"],page=n,reason=msg) for n,msg in doc["issues"])
        found={m["metric"] for m in doc["metrics"] if m["scope"]=="consolidated"}
        coverage.append(dict(**src,report_end=row["period_end"],role=role,pages=doc["pages"],ocr_pages=doc["ocr"],
                             tables=doc["tables"],metrics=len(doc["metrics"]) if primary else 0,
                             missing_consolidated=" ".join(sorted(set(METRICS)-found)),raw=doc["raw"]))
    write_csv("coverage",coverage)
    write_csv("issues",issues,["document_id","page","reason"])
    write_csv("ipo_disclosures",disclosures)
    write_csv("financial_metrics",metrics)
    verified=[m for m in metrics if m["status"].startswith("visual")]
    write_csv("verified_metrics",verified)
    summary=dict(documents=len(coverage),pages=sum(r["pages"] for r in coverage),
                 table_pages=sum(r["tables"] for r in coverage),ocr_pages=sum(r["ocr_pages"] for r in coverage),
                 normalized_rows=len(metrics),checked=len(verified),matches=sum(m["status"]=="visual match" for m in verified),
                 corrections=sum(m["status"]=="visual transcription" for m in verified),
                 issues=len(issues),disclosure_pages_by_tag=dict(Counter(d["section"] for d in disclosures)),
                 unmatched_checks=len(checks)-len(verified))
    (OUT/"validation.json").write_text(json.dumps(summary,indent=2),"utf8")
    print(summary,"cache hits",hits)
    if summary["unmatched_checks"]:
        raise ValueError("Missing reviewed rows. Inspect table evidence before release.")
    from evidence import publish
    publish(verified, coverage, summary)


if __name__=="__main__":
    main()
