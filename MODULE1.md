# AI-Based Investment Assessment of Stocks Using IPO Documents and Quarterly Financial Reports

## Review on Windows

From E:\SRIT\majorproject open data/review.html in a browser. The local document links require the adjacent data folders. Share an approved screenshot or print the inventory to PDF for the review. Check redistribution rights before sharing raw files. No Flask server, model or internet is required.

For VS Code select .venv\Scripts\python.exe. From the project root in PowerShell, rebuild the existing data offline and run checks.

```powershell
.\.venv\Scripts\python.exe module1.py
.\.venv\Scripts\python.exe -m pytest -q -W error::FutureWarning
.\.venv\Scripts\python.exe -m pip check
```

Only for a fresh checkout with Python 3.13 and no local environment, prepare it and acquire public sources first.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe module1.py --online
```

The online mode combines stages that were executed individually in development. It uses cached successes and recorded failures. Live coverage can differ. Avoid repeated requests to blocked sources. The original run retried interrupted transfers separately. Source discovery caches SEBI pages in data/pages. Never delete the cache or original bytes to force a rerun. Content hashes name the files. To add a missing quarter use manual intake below. The current period boundary is fixed at September 2026. Review dates and archive order before extending it. The Paytm archive mapping assumes newest first and requires the period to appear in opening pages. Review any source layout change before trusting results.

## Team acquisition checklist

Open data/validation/manual_checklist.csv. Each missing core document has a company, kind, period, source, filename, absolute destination, priority and reason. Start with the Paytm daily series and NIFTY 500 TRI. Split the other missing quarters by issuer. No further document is required for a Paytm extraction trial. Check original release times separately before using any features.

1. Use the official link. For missing results navigate to NSE or BSE corporate filings, financial results or integrated financial filings. Select the historical issuer symbol and reporting period. Prefer the original consolidated results. For March verify that the annual filing actually includes the three-month result. Keep revisions separate. Use normal browser access only.
2. Create the destination folder if absent. Save the original bytes using the filename from the checklist. If already occupied, keep the new copy outside intake until versions have been reviewed. Add a JSON file with the same stem next to the PDF. Include source_page_url (actual HTTPS landing page) and source_organization (publisher), optional direct_download_url, and publication_date in YYYY-MM-DD only if independently confirmed. Preserve the exchange timestamp and supporting evidence in your notes. Unknown dates must be omitted. Never enter period end as a substitute.
3. Keep original market exports separately in data/manual/originals. Supply normalized UTF-8 CSVs in data/manual using the checklist names. Daily stock header is `symbol,date,open,high,low,close,adjusted_close,volume,source_url`. Use the registry symbol, ISO dates, INR, ungrouped numbers and actual HTTPS provenance. Leave unavailable adjusted closes blank. Preserve original historical aliases separately. Benchmark header is `date,tri,source_url`. Use [Nifty Indices](https://www.niftyindices.com/reports) Total returns Index Values, NIFTY 500. Verify gross series identity and reinvestment treatment. No price index fallback.
4. Run the offline commands and inspect documents_index.csv, missing_documents.csv and market_coverage.csv. Files without a matching manual JSON remain outside coverage. Invalid PDFs are held for review. A malformed sidecar or daily file may stop the run. Correct the supplied metadata or normalized copy and rerun. Daily structural validation alone does not verify vendor identity, exchange sessions or adjustments.

## Design and limitations

The scripts use requests for download, pandas for typed exchanges, pypdf for verification of opening pages and specific stock data tables, and pytest for checks. Modules are flat to keep the pilot simple. No financial statement parsing or model pipeline is included. Catalogue dates refer to SEBI listings. A corporate event or document date alone does not establish the exact time of public dissemination.

A transfer can restart after interruption. Byte-range resume, generalized archive discovery, complete event reconciliation and automatic refresh of changed remote versions are outstanding. Successful variants with distinct hashes remain separate. An alternate issuer copy of the prospectus adds no independent observation. Manual PDF intake currently covers quarterly results and final prospectuses. Annual and draft versions require a reviewed source addition. Always inspect issuer, reporting duration, scope and publication evidence before downstream use.

## Viva notes

**Why hashes?** They detect byte changes and exact duplicates. They cannot prove authorship. Official provenance and content checks remain necessary.

**Why no predictions?** Daily matched total returns and point-in-time evidence are missing. Four issuers are a pipeline pilot. Monthly high and low values cannot reconstruct closing returns.

**Why 38 files but 37 slots?** Two different official files represent the same Paytm final prospectus. Count that disclosure once.
