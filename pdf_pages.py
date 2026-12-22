"""Module 2 page cache. Input manifest and original PDFs are read-only."""
import csv
import hashlib
import json
import re
from pathlib import Path

try:
    import pymupdf as pdf
except ImportError:
    pdf = None
from pypdf import PdfReader

OUT = Path("data/module2")
CACHE = OUT/"pages"
IPO = {"drhp", "rhp", "prospectus"}


def manifest():
    with Path("data/manifests/documents_index.csv").open(encoding="utf-8-sig") as source:
        return [r for r in csv.DictReader(source) if r["validation_status"] == "verified"]


def prepare(row: dict) -> Path:
    src = Path(row["local_file_path"])
    with src.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != row["file_hash"]:
            raise ValueError("PDF hash mismatch")
    CACHE.mkdir(parents=True, exist_ok=True)
    engine = pdf.VersionBind if pdf else "pypdf"
    path = CACHE / f"{row['file_hash']}-{engine}-v1.jsonl"
    if path.exists():
        return path
    tmp = path.with_suffix(".tmp")
    if not pdf:
        with PdfReader(src) as reader, tmp.open("w",encoding="utf8") as out:
            for i, page in enumerate(reader.pages,1):
                text = page.extract_text(extraction_mode="layout")
                item = dict(page=i,raw=text,lines=[" ".join(x.split()) for x in text.splitlines() if x.strip()],
                            ocr_used=False,status="text_layer" if len(text.strip())>=40 else "sparse")
                out.write(json.dumps(item)+"\n")
        tmp.replace(path)
        return path
    with pdf.open(src) as doc, tmp.open("w", encoding="utf8") as out:
        if len(doc) != int(row["pages"]):
            raise ValueError("Unexpected page count")
        for page in doc:
            try:
                text = page.get_text()
                # Group words by vertical position to retain table rows on scans with text layers.
                words = page.get_text("words")
                lines = []
                for x,y,x1,y1,w,*_ in sorted(words, key=lambda t: (t[1]+t[3],t[0])):
                    mid = (y+y1)/2
                    if not lines or mid-lines[-1][0] > 3.1:
                        lines.append((mid, []))
                    lines[-1][1].append((x,w))
                layout = [" ".join(w for _,w in sorted(line)) for _,line in lines]
                sparse = len(re.sub(r"\W","",text)) < 40
                state = ("check_image" if page.get_images() else "sparse") if sparse else "text_layer"
                item = dict(raw=text, lines=layout, status=state)
            except (RuntimeError, ValueError) as error:
                item = dict(raw="", lines=[], status="failed", error=str(error))
            item.update(page=page.number+1, ocr_used=False)
            out.write(json.dumps(item, ensure_ascii=False)+"\n")
    tmp.replace(path)
    return path


if __name__ == "__main__":
    for r in sorted(manifest(),key=lambda r: r["document_type"]!="quarterly"):
        print(r["company_id"], r["document_type"], r["period_end"], prepare(r).stem[:8], flush=True)
