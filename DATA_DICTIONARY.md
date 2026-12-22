# Module 1 data dictionary

See tables.py for the complete ordered column lists, nullable types and CSV reader. Blank means unknown or inapplicable, never zero. UTF-8 CSV, ISO date or UTC checked time, string identifiers, nullable Int64 counts, Float64 measurements and boolean flags. All paths below are under data/.

| File | Meaning and constraints |
|---|---|
| manifests/companies.csv | Internal company_id pa, et, ny, sw. Legal and brand names, NSE symbol, BSE text code and ISIN from linked NSE filings. IPO source refers to prospectus cover and offer schedule (Swiggy pages 2–3). Issue price in INR per offered share before later actions. Listing source separately linked. Optional vendor, sector and historical fields provisional or blank. |
| manifests/corporate_actions.csv | Event evidence, announcement and effective dates. Nykaa bonus allotment date is not an ex-date. Partial register only. |
| manifests/documents_index.csv | One source candidate per row including failures. document_id derives from URL and available hash. file_hash is SHA-256, file_size in bytes, pages physical PDF count. Verified means format, digest and opening content checks. Publication and retrieval are separate. Annual period from issuer archive, quarter as fiscal Q1–Q4. HTTP null for manual or failed transport. |
| manifests/financial_calendar.csv | One issuer and quarter ending after listing. FY begins April. available means a verified local quarterly PDF. An unknown publication time blocks point-in-time use. |
| validation/dataset_coverage.csv | Final prospectus flag and counts of expected, verified and missing quarterly slots. Excludes ancillary versions. |
| validation/missing_documents.csv and manual_checklist.csv | Missing core documents by issuer, period, route and destination. Checklist adds daily histories. P1 first. |
| validation/data_quality_report.json | Verified files versus distinct issuer/type/period slots, unresolved publication dates, review items and core gaps. |
| validation/source_log.csv | HTTP attempts, including earlier failures. See also requests.jsonl, attempts and discovery pages. A successful retry does not erase an earlier failure. |
| market/PAYTM_monthly_NSE.csv | date is a calendar month key only. November 2021 starts at listing. High and low in INR, total NSE volume in shares, pages is one-based PDF page, hash and link identify annual report. No synthetic daily values. |
| validation/market_coverage.csv | Daily file status, row count and dates. Zero rows indicates missing history. Manual daily stock and TRI contracts are in MODULE1.md. |

## Module 2 · data/module2

- coverage.csv joins document_id to source metadata, physical page count, OCR count, detected table pages, raw cache, coverage and missing consolidated labels. Missing includes unsupported and genuinely unreported fields.
- pages/*.jsonl holds original extracted text, lines and text-layer status. documents/<document_id>/clean.jsonl holds cleaned text, one-based page, primary section and OCR flag. sections.json records inferred inclusive spans. tables.jsonl includes raw header and row text, column role candidates and statement type. summary.json is the incremental cache.
- financial_metrics.csv includes all candidate and checked rows with provenance. verified_metrics.csv contains only visually reviewed values. Source line numbers are one-based grouped lines, blank for manual-only records. Scope is consolidated or standalone. Duration is quarter, half_year, year or as_at. Original reported values and units remain alongside normalized INR or INR/share. Status distinguishes text candidate, visual match and visual transcription. Publication time may remain blank. No availability assumption. Audit signals are header hints only.
- ipo_disclosures.csv indexes source-linked page excerpts by tag. Use the full clean page for context. Review repeated sections across prospectus versions. page_checks.csv and disclosure_checks.csv in the project root store review evidence.
- issues.csv has document, page and reason. validation.json reports counts and checked identities. review.html and paytm_sample.md are descriptive only.


## 22 December 2026 | Module 3 pilot and market intake

MODULE3.md defines passage, chunk, dictionary, evidence, risk, feature, inspection and demonstration term schemas in data/module3. Join using document_id and passage_id, then chunk_id for sentiment. Blank numeric features mean unavailable. MARKET_INTAKE.md defines manifest, daily, coverage, issues and monthly under data/market_intake/2026-12-21. Series and date identify a daily record. File and record trace to hashed exports.


## 22 December 2026 | Module 4

See MODULE4.md and data/module4/feature_dictionary.csv for formulas, units, sources and timing. integrated_features.csv keys are company_id and period_end. Annual context stays separate. Blank means unavailable. Price spread uses PRI. Every predictive_clearance is false.


## 22 December 2026 | Module 5

MODULE5.md defines data/module5 schemas. Use comparison_id for comparison-linked disclosures, company_id and period_end with object_code for cumulative proceeds. Monetary values are INR crore unless expressly marked as original units. Blank values remain unknown. See disclosure_evidence.json for supporting terms.
