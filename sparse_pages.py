"""Render only near-empty pages with substantial ink for optional Windows OCR."""
import json
from pdf_pages import OUT, manifest, pdf, prepare

OCR = OUT/"ocr"


def page_key(row, number):
    return OCR/f"{row['file_hash']}-{number}"


def render():
    OCR.mkdir(exist_ok=True, parents=True)
    for row in manifest():
        with prepare(row).open(encoding="utf8") as f:
            sparse = [p["page"] for p in map(json.loads, f) if p["status"] != "text_layer"]
        if not sparse:
            continue
        with pdf.open(row["local_file_path"]) as doc:
            for n in sparse:
                key = page_key(row,n)
                if any(key.with_suffix(x).exists() for x in (".png",".skip",".txt")):
                    continue
                page = doc[n-1]
                thumb = page.get_pixmap(matrix=pdf.Matrix(.5,.5),colorspace=pdf.csGRAY)
                if sum(b<170 for b in thumb.samples) < thumb.width*thumb.height*.006:
                    key.with_suffix(".skip").touch()
                    continue
                zoom = min(2.2,3000/max(page.rect.width,page.rect.height))
                page.get_pixmap(matrix=pdf.Matrix(zoom,zoom)).save(key.with_suffix(".png"))


if __name__=="__main__":
    render()
