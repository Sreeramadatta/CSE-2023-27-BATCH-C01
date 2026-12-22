# AI based stock investment assessment using IPOs and Financial Report analysis

## Module 2 · Document processing and information extraction

For the December 26 review open [the evidence page](data/module2/review.html) locally with the data directory intact. Show the quarter, balance sheet and half-year separately. Click the source for revenue and compare the printed 2,648 with the text layer's 2.648. Never substitute 2.648 crore. Show the offer allocation page as a proposal only. No investment, sentiment or prediction results are included.

### Windows reproduction

Use PowerShell at E:\SRIT\majorproject and the existing environment. No activation required. On a new environment install requirements-module2.txt first and restore the verified Module 1 PDFs, original manifest and project review CSVs. The M1 source-only ZIP predates M2. Avoid rerunning M1 just to view M2.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe module2.py
$temp = ".venv/pytest-m2-" + [Guid]::NewGuid().ToString("N")
.\.venv\Scripts\python.exe -m pytest -q -W error::FutureWarning --basetemp $temp -p no:cacheprovider
Start-Process .\data\module2\review.html
```

A new pytest base directory avoids Windows ACLs on earlier test trees. The test suite includes integration tests that expect the real pilot outputs. For a new verified document or clean rebuild, first prepare text and optional English OCR.

```powershell
.\.venv\Scripts\python.exe pdf_pages.py
.\.venv\Scripts\python.exe sparse_pages.py
.\ocr_pages.ps1
.\.venv\Scripts\python.exe module2.py
```

Use Windows PowerShell with local English OCR installed. Where script execution is restricted, review ocr_pages.ps1 and run its commands interactively in PowerShell, as used for the pilot. No policy change is necessary. Without OCR, sparse pages remain flagged and results can differ. A failed or blank OCR page needs original-page review. Optional PyPDF fallback gives a different layout. The measured results require the pinned PyMuPDF environment.

### Data flow and safeguards

1. Read verified manifest rows. Recompute each original SHA-256 before reuse. Cache original extracted text and grouped row lines by file hash and engine. Number physical pages from 1. Raw PDFs remain untouched. Cache records describe the native pass. Clean records indicate whether later Windows OCR was used.
2. Check pages with fewer than 40 non-whitespace word characters. Render pages with at least 0.6% dark thumbnail pixels. Low-ink pages remain in the queue. Windows OCR is local, English only and may corrupt symbols, amounts and reading order. No automatic normalized row is accepted from OCR fallback. Embedded text layers may themselves contain prior OCR errors.
3. Classify headings and carry sections forward. Remove frequent short edge lines from cleaned text. IPO excerpts index full page records, sometimes under several tags. Heading boundaries, narrative reading order and page tags are heuristic. No semantic sentiment or risk classification was attempted.
4. Identify face statements with row and header evidence. Tables retain physical page, header, source lines, row candidates and detected column roles. Repeated titles preserve continuation pages separately. Inspect tables without headers manually. First current column only for automatic normalization. Keep comparator and cumulative cells in evidence. No manufactured quarterly cash flows or balances. Annual note numbers can precede values. Normalize via Decimal to INR, EPS to INR per share. Unknown, ambiguous or unsupported cells remain missing. No price, ratio, imputation or historical availability inference.
5. Exact byte duplicates do not enter analytical exports twice. The first prospectus per issuer and document type is indexed for analysis. Additional copies remain inspectable. Review version identity before replacing an offer or adding amendments. DRHP, RHP and final texts overlap and must not be pooled as independent observations. Distinct financial versions keep separate IDs. Restatement flags reflect explicit table title evidence only. No XBRL comparison was possible.
6. Document caches also depend on manifest row, parser, relevant page checks and OCR contents. Rebuilds read cached summaries. Newly acquired PDFs enter after M1 validation. Do not edit generated cache files. If a verified source changes, retain the old bytes and register a new version. No downstream historical use until actual dissemination is confirmed.

### Correction workflow

Use coverage.csv to locate the source PDF, document folder and physical page. Check the printed label, scope, date, duration, unit, sign and column. Add a page_checks.csv entry for a supported metric with the exact file hash and printed token. Use the existing vocabulary, date format and reviewer attribution. Record changes and reasons in CHANGELOG.md and retain prior review history. The key is one metric per file and page, so additional same-metric columns require a schema extension. Never substitute estimated values. Rerun and inspect verified_metrics.csv and validation.json. A visual transcription can rescue an unreadable row and is not an automatic success. The checks were performed by Codex against rendered originals. Student sign-off remains pending.

### Validation and scope

83 inspected consolidated cells comprise 74 quarterly-report cells, six annual-report cells and three restated IPO cells. Of these 35 matched the accepted automatic path, 48 required visual input or confirmation after conservative rejection. This selected sample cannot estimate general extraction accuracy. 22 checked income identities and one balance sheet equality reconcile. Five targeted final prospectus sections matched their inspected pages. No full precision or recall study has been conducted. 260 unreviewed numerical candidates and all unconfirmed section tags require further review. Do not train on the combined CSV.

### Python 3.13 downstream assessment

Windows CPython 3.13 wheels were listed by [PyTorch](https://pypi.org/project/torch/#files) and [scikit-learn](https://pypi.org/project/scikit-learn/#files). [XGBoost](https://pypi.org/project/xgboost/#files) lists a Windows x64 Python 3 wheel. [ProsusAI FinBERT](https://huggingface.co/ProsusAI/finbert) is a BERT sentiment checkpoint used with [Transformers](https://pypi.org/project/transformers/) and an appropriate runtime. Check CPU builds, tokenizers, native Windows runtime, NumPy/SciPy compatibility, checkpoint license and label mapping before installation. Wheel availability alone cannot demonstrate joint compatibility. None of these downstream libraries or models were installed or run. The interpreter remains Python 3.13.1. Check PyMuPDF licensing before distributing software.

### Viva

**Why can a perfectly readable PDF give a wrong number?** Its searchable layer can contain OCR punctuation errors. Page evidence and accounting reconciliations help detect these.

**Why keep role and duration separate?** A quarter and cumulative half year can share the same end date. Both can be current while covering different periods.

**Why keep the filing ID?** Revisions can change values for the same historical period. The source version and public date determine what was knowable.
