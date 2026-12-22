"""Fetch only the official academic lexicon and one revision of ProsusAI/finbert."""
import csv
import hashlib
import json
from pathlib import Path

import requests

OUT = Path("data/module3")
ASSETS = OUT/"assets"
MODEL = "ProsusAI/finbert"
REVISION = "0bc2ac10dda6929bcb1f77ccc43c7ec5c424f031"
LM_SHA="e2d1328682bab7d2187684fb9f5420bb730401c9eefc00daf835edd203f4859d"
LM = ASSETS/"Loughran-McDonald_MasterDictionary_1993-2025.csv"
LM_URL = "https://drive.google.com/uc?export=download&id=1iq2RUf8qGFEAk1g8wQntP3habOnR3fXF"
CATEGORIES = ("positive","negative","uncertainty","litigious","constraining")
LABELS = ("positive","negative","neutral")


# SHA-256 pins for the exact local academic run, independent of future changes on main.
PINS = {
    "config.json":"f6449ddda85eb726207a40be59c0cd3bd4b142ccb27298d5e45f9ae3396b1abe",
    "tokenizer_config.json":"ffc7913f6084b138dad68de5a0c2f0ee25ac983709260901e01f53be5796b9d9",
    "special_tokens_map.json":"303df45a03609e4ead04bc3dc1536d0ab19b5358db685b6f3da123d05ec200e3",
    "vocab.txt":"07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3",
    "model.safetensors":"e5897858ff819aad7629b96ce521ae5477952d03634ef5dd30ed2d76357a9f00",
}


def register_snapshot():
    """Require exact data-only files before inference."""
    target=ASSETS/"checkpoint.json"
    for name,digest in PINS.items():
        if sha(ASSETS/name)!=digest:
            raise ValueError("Unexpected checkpoint asset "+name)
    if not target.exists():
        target.write_text(json.dumps(dict(model=MODEL,revision=REVISION,weight="model.safetensors",
            files=PINS,sha256=PINS["model.safetensors"],license="cc-by-nc-sa-4.0"),indent=2),"utf8")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def download(url, path, expected=None):
    if path.exists():
        if expected and sha(path)!=expected:
            raise ValueError(f"Unexpected digest {path.name}")
        return
    tmp=path.with_suffix(path.suffix+".part")
    with requests.get(url,stream=True,timeout=(12,90)) as response:
        if response.status_code!=200:
            raise RuntimeError(f"HTTP {response.status_code} for {path.name}")
        if "text/html" in response.headers.get("Content-Type",""):
            raise ValueError("HTML instead of "+path.name)
        with tmp.open("wb") as f:
            for block in response.iter_content(1024*512):
                f.write(block)
    if expected and sha(tmp)!=expected:
        raise ValueError("Digest mismatch")
    tmp.replace(path)
    print(path.name,path.stat().st_size,flush=True)


def lexicon(path=LM):
    if sha(path)!=LM_SHA:
        raise ValueError("Dictionary changed. Verify the release before use.")
    with path.open(encoding="utf-8-sig") as f:
        rows=csv.DictReader(f)
        rows.fieldnames=[x.lower() for x in rows.fieldnames]
        words={r["word"].lower():[c for c in CATEGORIES if int(r[c])>0] for r in rows}
    if len(words)<50000 or not all(any(c in x for x in words.values()) for c in CATEGORIES):
        raise ValueError("Incomplete dictionary")
    return words


def model_assets():
    # The official main URLs are accepted only when the content matches our pinned bytes.
    for name,expected in PINS.items():
        download(f"https://huggingface.co/{MODEL}/resolve/main/{name}",ASSETS/name,expected)
    register_snapshot()


if __name__=="__main__":
    ASSETS.mkdir(parents=True,exist_ok=True)
    try:
        download(LM_URL,LM,LM_SHA)
        print("LM",len(lexicon()),sha(LM),flush=True)
    except (requests.RequestException,RuntimeError,ValueError,KeyError) as exc:
        print("Lexicon unavailable",str(exc)[:130],flush=True)
    model_assets()
