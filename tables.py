"""Explicit nullable CSV contracts shared by acquisition and validation."""
from pathlib import Path
import pandas as pd

SCHEMAS = {
    "companies": "company_id legal_name former_names brand_name nse_symbol historical_symbols bse_scrip_code isin market_data_ticker sector industry ipo_open_date ipo_close_date listing_date issue_price investor_relations_url source_url verification_status verified_at known_limitations",
    "corporate_actions": "company_id event announcement_date effective_date source_url",
    "documents_index": "document_id company_id document_type financial_year quarter period_start period_end publication_date publication_timestamp source_organization source_page_url direct_download_url local_file_path file_size file_hash http_status content_type download_status validation_status extraction_status checked_at pages remarks",
    "financial_calendar": "company_id financial_year quarter period_start period_end publication_date available",
    "dataset_coverage": "company_id prospectus expected_quarters verified_quarters missing_quarters",
    "missing_documents": "company_id legal_name document_type period_end source expected_filename destination priority reason",
    "prices": "symbol date open high low close adjusted_close volume source_url",
    "benchmark": "date tri source_url",
    "market_coverage": "symbol start end rows status source_url",
}
SCHEMAS["companies"] += " ipo_source listing_source"
DATES = set("date start end listing_date period_start period_end ipo_open_date ipo_close_date announcement_date effective_date publication_date verified_at".split())


def dtype(name):
    if name in DATES:
        return "datetime64[ns]"
    if name in ("checked_at", "publication_timestamp"):
        return "datetime64[ns, UTC]"
    if name in "prospectus available".split():
        return "boolean"
    if name in "file_size http_status pages volume rows expected_quarters verified_quarters missing_quarters".split():
        return "Int64"
    if name in "open high low close adjusted_close issue_price tri".split():
        return "Float64"
    return "string"


def typed(name, records):
    cols = SCHEMAS[name].split()
    frame = pd.DataFrame(records, columns=cols)
    for col in cols:
        if dtype(col).startswith("datetime"):
            frame[col] = pd.to_datetime(frame[col], utc=col.endswith(("timestamp", "checked_at")), format="mixed")
        elif dtype(col) == "boolean":
            frame[col] = frame[col].replace({"True": True, "False": False})
        frame[col] = frame[col].astype(dtype(col))
    return frame


def read(path, name):
    frame = pd.read_csv(path, dtype="string", keep_default_na=False, na_values=[""])
    if list(frame) != SCHEMAS[name].split():
        raise ValueError(f"Unexpected columns in {path}")
    return typed(name, frame)


def write(folder: Path, name, records, filename=None):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (filename or name + ".csv")
    frame = typed(name, records)
    tmp = path.with_suffix(".tmp")
    frame.to_csv(tmp, index=False)
    pd.testing.assert_frame_equal(frame, read(tmp, name), check_freq=False, check_exact=False)
    tmp.replace(path)
    return frame
