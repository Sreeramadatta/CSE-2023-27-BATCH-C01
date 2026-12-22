"""Cache exact source bytes. Never overwrite a previous acquisition."""
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import re
import requests
from discover import CACHE, PAGES

ROOT = Path("data")
LOG = ROOT / "requests.jsonl"


def attempts():
    """Immutable per-attempt files avoid simultaneous Windows append conflicts."""
    rows = [json.loads(x) for x in LOG.read_text("utf8").splitlines()] if LOG.exists() else []
    rows.extend(json.loads(p.read_text("utf8")) for p in (ROOT / "attempts").glob("*.json"))
    return sorted(rows, key=lambda r: r["checked_at"])


def digest(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def fetch(url: str, kind: str, refresh=False) -> dict:
    """Log attempts, reuse validated bytes by digest and bound transient retries."""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or kind not in ("html","pdf","json"):
        raise ValueError("Invalid source")
    if not refresh:
        for row in reversed(attempts()):
            if row["url"] == url:
                if not row.get("path"):
                    return row
                path = Path(row["path"])
                if path.is_file() and digest(path.read_bytes()) == row["hash"]:
                    return row
                break
    folder = ROOT / "raw" / kind
    folder.mkdir(parents=True, exist_ok=True)
    for attempt in range(2):
        time.sleep(1.2 * 2**attempt)
        row = dict(url=url, checked_at=datetime.now(timezone.utc).isoformat())
        try:
            with requests.get(url, timeout=(6, 15), stream=True) as r:
                row.update(status=r.status_code, mime=r.headers.get("Content-Type", ""),
                           resolved=r.url)
                r.raise_for_status()
                buf = bytearray()
                for chunk in r.iter_content(65536):
                    buf.extend(chunk)
                    if len(buf) > 120_000_000:
                        raise ValueError("Oversize")
                if not buf:
                    raise ValueError("Empty response")
                key = digest(buf)
                path = folder / (key + "." + kind)
                if not path.exists():
                    with path.open("xb") as out:
                        out.write(buf)
                if digest(path.read_bytes()) != key:
                    raise ValueError("Local hash conflict")
                row.update(hash=key, path=path.as_posix(), size=len(buf))
        except (requests.RequestException, ValueError) as exc:
            row["error"] = str(exc)
        archive = ROOT / "attempts"
        archive.mkdir(exist_ok=True)
        record = json.dumps(row)
        target = archive / (digest(record.encode()) + ".json")
        temp = target.with_suffix(".tmp")
        temp.write_text(record, "utf8")
        temp.replace(target)
        print(row.get("status"), row.get("size"), url, flush=True)
        if "IncompleteRead" not in row.get("error","") and row.get("status") not in (502, 503, 504) and not (
                "error" in row and "status" not in row):
            break
    return row


def prospectus(key):
    page = "ipo_" + key
    html = (CACHE / page).read_text("utf8")
    link = re.search(r"file=([^'\"]+\.pdf)", html)[1]
    return urljoin(PAGES[page], link)


if __name__ == "__main__":
    fetch("https://ir.paytm.com/financial-results", "html")
    for code in ("pa", "sw", "ny", "et"):
        fetch(prospectus(code), "pdf")
