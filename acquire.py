"""Build pilot reports offline from immutable downloads and optional manual evidence."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from discover import CACHE, PAGES
from download import attempts, ROOT, digest, prospectus
from annual import AGM, reports
from offers import OFFERS, BASE, link
from registry import ACTIONS, PILOT, companies
from results import PAYTM, links
from supplement import ALT, NY_Q2, PA_AR
from tables import write

M = ROOT / "manifests"
V = ROOT / "validation"
INBOX = ROOT / "manual"


def periods(key):
    """Listing quarter through Q2 FY2026-27, inclusive."""
    listing = PILOT[key][4]
    return list(pd.date_range(listing, "2026-09-30", freq="QE-MAR"))


def period(end):
    if end is None:
        return {}
    q = end.to_period("Q-MAR")
    return dict(period_start=q.start_time, period_end=end,
                financial_year=f"FY{q.qyear-1}-{q.qyear%100:02}", quarter=f"Q{q.quarter}")


def validate_pdf(path, mime, expected, key, kind, end):
    """Check saved bytes and filing identity without extracting research features."""
    blob = path.read_bytes()
    if mime.split(";")[0].lower() != "application/pdf":
        raise ValueError("Unexpected MIME")
    if not blob.startswith(b"%PDF-") or b"%%EOF" not in blob[-2048:] or digest(blob) != expected:
        raise ValueError("Invalid PDF signature, terminator or hash")
    pdf = PdfReader(path)
    pages = len(pdf.pages)
    if pages < 2:
        raise ValueError("Check unusually short filing")
    text = ""
    for page in pdf.pages[:min(5, pages)]:
        text += re.sub("[^a-z0-9]", "", page.extract_text().lower())
        if kind == "annual" and key == "pa" and "paytm" in text and "annualreport" in text:
            return pages
        if PILOT[key][-1] not in text:
            continue
        if kind == "rhp" and "redherringprospectus" in text[:100] and "draft" not in text[:80]:
            return pages
        if kind == "drhp" and "draftredherringprospectus" in text[:100]:
            return pages
        if kind == "prospectus" and "prospectus" in text and "redherringprospectus" not in text[:80]:
            return pages
        if kind == "annual" and "annualreport" in text:
            return pages
        if kind == "quarterly" and end.strftime("%B%d%Y").lower() in text and "financialresults" in text and "quarter" in text:
            return pages
    raise ValueError("Review issuer, type or period manually")


def document(key, kind, end, url, page, source, row, published=None):
    item = dict(company_id=key, document_type=kind, **period(end), direct_download_url=url,
                source_page_url=page, source_organization=source, publication_date=published,
                local_file_path=row.get("path"), file_hash=row.get("hash"), file_size=row.get("size"),
                http_status=row.get("status"), content_type=row.get("mime"),
                checked_at=row.get("checked_at"), extraction_status="not started",
                download_status="saved" if row.get("path") else "missing",
                validation_status="unverified", remarks=row.get("error", "No local file"))
    item["document_id"] = digest((url + (row.get("hash") or "")).encode())
    if row.get("path"):
        try:
            item["pages"] = validate_pdf(Path(row["path"]), row["mime"], row["hash"], key, kind, end)
            item.update(validation_status="verified", remarks="Publication pending" if not published else "Date only")
        except (OSError, ValueError, PdfReadError, KeyError) as error:
            item.update(validation_status="review", remarks=str(error))
    return item


def manual(key, kind, end, name):
    """Manual sidecar records independent provenance. Never edit submitted files."""
    path = INBOX / key / name
    info = path.with_suffix(".json")
    if not (path.exists() and info.exists()):
        return None
    meta = json.loads(info.read_text("utf-8-sig"))
    url = meta["source_page_url"]
    if not urlsplit(url).hostname or not url.startswith("https://") or urlsplit(url).username:
        raise ValueError("Missing manual provenance")
    if meta.get("publication_date") and end is not None and pd.Timestamp(meta["publication_date"]) < end:
        raise ValueError("Publication precedes reporting period end")
    blob = path.read_bytes()
    sha = digest(blob)
    dest = ROOT / "raw" / "pdf" / (sha + ".pdf")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        with dest.open("xb") as f:
            f.write(blob)
    row = dict(path=dest.as_posix(), hash=sha, size=len(blob), mime="application/pdf",
               checked_at=datetime.fromtimestamp(dest.stat().st_mtime, timezone.utc).isoformat())
    return document(key, kind, end, meta.get("direct_download_url") or url, url,
                    meta["source_organization"], row, meta.get("publication_date"))


def collect():
    raw = {r["url"]: r for r in attempts()}
    docs = []
    for (key, kind), suffix in OFFERS.items():
        page = BASE + suffix
        if raw.get(page, {}).get("path") and (entry := link(raw[page])):
            url, date = entry
            docs.append(document(key, kind, None, url, page, "SEBI", raw.get(url, {}),
                                 datetime.strptime(date, "%b %d, %Y").date()))
    if raw.get(AGM, {}).get("path"):
        for url in reports(raw[AGM]):
            year = int(url[-8:-4])
            item = document("pa", "annual", None, url, AGM, "Paytm", raw.get(url, {}))
            item.update(period_start=pd.Timestamp(year-1,4,1), period_end=pd.Timestamp(year,3,31),
                        financial_year=f"FY{year-1}-{year%100:02}")
            docs.append(item)
    for key in PILOT:
        page = "ipo_" + key
        if (CACHE / page).exists():
            url = prospectus(key)
            date = re.search("<h5>(.*?)</h5>", (CACHE / page).read_text("utf8"))[1]
            docs.append(document(key, "prospectus", None, url, PAGES[page], "SEBI",
                                 raw.get(url, {}), datetime.strptime(date, "%b %d, %Y").date()))
    for key, url, kind, end in [("pa", ALT, "prospectus", None),
                                 ("ny", NY_Q2, "quarterly", pd.Timestamp("2026-09-30")),
                                 ("pa", PA_AR, "annual", None)]:
        if url in raw:
            docs.append(document(key, kind, end, url, url, urlsplit(url).hostname, raw[url]))
    if raw.get(PAYTM, {}).get("path"):
        urls = links(raw[PAYTM])
        for url, end in zip(urls, reversed(periods("pa"))):
            item = document("pa", "quarterly", end, url, PAYTM, "Paytm", raw.get(url, {}))
            if end == pd.Timestamp("2026-09-30") and item["validation_status"] == "verified":
                item.update(publication_date="2026-10-26", remarks="Issuer earnings release date. Exchange time pending. https://paytm.com/document/ir/financial-results/fy2026-27/Earnings-Release_Q2-FY27_USD_Paytm-.pdf")
            docs.append(item)
    return docs


def unique_verified(docs):
    accepted = {}
    seen = set()
    for d in docs:
        if d["validation_status"] != "verified":
            continue
        key = (d["company_id"], d["document_type"], d.get("period_end"))
        if d["file_hash"] in seen:
            d.update(validation_status="duplicate", remarks="Identical bytes already indexed")
            continue
        seen.add(d["file_hash"])
        accepted.setdefault(key, d)
    return accepted


def main():
    docs = collect()
    calendar, gaps, coverage = [], [], []
    for key in PILOT:
        for end in [None] + periods(key):
            kind = "quarterly" if end is not None else "prospectus"
            name = f"{end.date()}.pdf" if end is not None else "prospectus.pdf"
            added = manual(key, kind, end, name)
            if added:
                docs.append(added)
    accepted = unique_verified(docs)
    for key, co in PILOT.items():
        count = 0
        for end in [None] + periods(key):
            kind = "quarterly" if end is not None else "prospectus"
            item = accepted.get((key, kind, end))
            if end is not None:
                count += bool(item)
                calendar.append(dict(company_id=key, **period(end), available=bool(item),
                                     publication_date=item.get("publication_date") if item else None))
            if not item:
                gaps.append(dict(company_id=key, legal_name=co[0], document_type=kind, period_end=end,
                                 source=co[5] if end is not None else PAGES["ipo_"+key],
                                 expected_filename=f"{end.date()}.pdf" if end is not None else "prospectus.pdf",
                                 destination=str((INBOX / key).resolve()), priority="P1" if key=="pa" or end is None else "P2",
                                 reason="No verified local copy. Check archive or exchange filings."))
        n = len(periods(key))
        coverage.append(dict(company_id=key, prospectus=(key, "prospectus", None) in accepted,
                             expected_quarters=n, verified_quarters=count, missing_quarters=n-count))
    registry = write(M, "companies", list(companies()))
    validate_registry(registry)
    write(M, "corporate_actions", ACTIONS)
    write(M, "documents_index", docs)
    write(M, "financial_calendar", calendar)
    write(V, "missing_documents", gaps)
    print(write(V, "dataset_coverage", coverage).to_string(index=False))
    quality = dict(verified_slots=len(accepted), missing_required=len(gaps),
                   verified_files=sum(d["validation_status"]=="verified" for d in docs),
                   publication_unresolved=sum(not d.get("publication_date") for d in accepted.values()),
                   review=[d["direct_download_url"] for d in docs if d["validation_status"]=="review"],
                   limitations="Gaps count final prospectuses and quarterly PDFs only. Original dissemination, amendments, actions and market sessions need reconciliation.")
    (V / "data_quality_report.json").write_text(json.dumps(quality, indent=2), "utf8")


def validate_registry(frame):
    for field in ("company_id", "nse_symbol", "bse_scrip_code", "isin"):
        if frame[field].isna().any() or frame[field].duplicated().any() or frame[field].str.strip().eq("").any():
            raise ValueError(f"Missing or duplicate {field}")
    if set(frame.company_id) != set(PILOT) or not frame["isin"].str.fullmatch(r"IN[A-Z0-9]{10}").all():
        raise ValueError("Check pilot membership or ISIN")
    if not ((frame.ipo_open_date <= frame.ipo_close_date) & (frame.ipo_close_date < frame.listing_date)).all():
        raise ValueError("IPO chronology")


if __name__ == "__main__":
    main()
