# AI based stock investment assessment using IPOs and Financial Report analysis

## Accelerated delivery approved 21 December 2026

Only M1 authorized. Each later module requires explicit approval. Use the detailed acceptance table below as a backlog, with dates here superseding original estimates.

- **Review prototype, 21–26 Dec.** 21–22 M1 verify four identities, prioritize one issuer with IPO, multiple results, market evidence, hashes and coverage. 23 M2 trace a small financial table and narrative to pages. 24 M3 baseline sentiment and risks then M4 ratios and historical chart. 25 M5 compare a measurable disclosure and package a preliminary descriptive assessment with CSVs and sources. 26 demonstrate offline. If approvals or data slip, present only verified earlier outputs.
- **Functional academic MVP, 27–31 Dec.** 27 M6 dated snapshots and separate mature outcomes. 28 M7 and M8 feasibility checks, train and evaluate only if supported. 29 M9 source-linked descriptive assessment if prediction unsupported. 30 M10 minimal SQLite and Flask local views. 31 reproduce offline and document. High risk even with immediate reviews. Full specification and credible generalization infeasible by December 31.
- **January 2027.** Complete history, audit extraction and timing, validate core pretrained FinBERT inference in short CPU batches if deferred, evaluate sample needs only after end-to-end operation. Expansion requires separate permission. Finish remaining UI, model comparisons and academic evidence. Optional fine-tuning, RoBERTa and neural models last.

M1 pilot gate allows documented gaps with student acceptance when four identifiers, one usable IPO and quarterly set, provenance, validation, coverage, market limitations, tests and inspected outputs support M2. Full completeness still requires historical reconciliation.

## Architecture and scope

Keep the ten specification modules. Separate future outcomes from the feature pipeline physically. A single wide CSV containing future returns and predictors invites accidental leakage. Keep processing offline and serve saved results locally to avoid reprocessing PDFs during demonstrations.

    Verified sources or manual intake → immutable files + versioned manifest
    PDFs / XBRL → reviewed facts and sections → text and financial features
    Prices / actions → historical market features
    IPO evidence + subsequent facts → dated comparisons
    Available features → frozen snapshots → inference → explanations
    Future prices + benchmark → isolated outcomes → keyed training join only
    Training → temporal evaluation → approved artifact + evaluation records
    SQLite read views + local evidence + saved results → Flask → browser / PDF

**Pilot MVP** covers four-company acquisition and gap reporting, reviewed extraction, risk and sentiment baselines, core ratios and market trends, evidence-linked comparisons, dated snapshots, real mature labels where possible and an offline company view with sources and limitations. Display insufficient evidence when appropriate.

**Predictive MVP** additionally requires justified cohort expansion, baseline and fused comparisons, held-out evaluation and appropriate explanations. Without this evidence the central predictive question remains open. **Full specified delivery** includes the model suite, seven experiments, ten pages, report export and academic package below. Deferral beyond submission needs approval. **Optional** work includes transformer fine-tuning, neural fusion, additional horizons, sector indices, simulation, PostgreSQL, GPU acceleration and dark mode.

### Proposed storage and interfaces

Start with typed CSV exchanges and immutable files. Use a manifest as the acquisition record. Load reviewed versions into SQLite with a single writer and transactional imports. Regenerate exports from a named snapshot after import. Avoid competing edits to CSV and database. Proposed relational design follows, with surrogate primary keys, foreign keys to named parents and unique business keys in parentheses.

| Relations | Identity and integrity |
|---|---|
| companies, company_identifiers | Stable company ID, identifiers (company, type, venue, valid_from). Prevent overlapping assignments of the same code to different securities. |
| documents, document_versions, document_sections | Company → filing → version → page span. Unique filing + version, content hash references reusable bytes. Keep source URLs separately for mirrors. |
| financial_statements, financial_values, corrections | Version + period + duration + scope + audit basis, then metric + dimensions. Preserve original text, currency, scale, normalized value and reviewer history. |
| market_prices, benchmark_prices, corporate_actions | Instrument + session + source vintage, action + effective date + source reference. Track announcement time separately. |
| textual_features, risk_factors, financial_ratios | Section or statement references, feature definition version, available time and evidence links. |
| ipo_disclosures, ipo_objectives, performance_comparisons | Disclosure span → objective → observation + as-of date + method. Require evidence for determinate status. |
| feature_snapshots, snapshot_inputs, outcomes, training_observations | Company + period + assessment + build version. Outcome keyed by snapshot + horizon + benchmark + policy. Training membership by experiment and fold. |
| model_versions, predictions, prediction_explanations | Artifact hash and training cutoff, model + snapshot, explanation + evidence references. |
| processing_logs, data_quality_issues | Run + stage + record reference, severity and disposition. |

Use text identifiers, ISO dates, UTC timestamps with original offset retained, scaled integers or exact decimal text for money and real values for derived ratios. Check date order, units, allowed states and nullable reasons. Index issuer/time, document hash and label availability. Test foreign keys, rollback and duplicate imports. Deliver the physical schema and ER diagram incrementally with each owning module.

### Hardware, stack and responsibilities

Ryzen 7 5700U and 16 GB RAM should support the pilot on CPU. A hypothetical 1,200 × 100 float64 matrix is about 0.96 MB before overhead. One 300 dpi A4 RGB page is about 26 MB uncompressed, so 500 simultaneous pages could consume about 13 GB before OCR copies. Stream one page at a time, cache by hash, OCR only failed pages, start with one worker and avoid concurrent model searches. Measure peak working set, elapsed time and disk per document, then project storage including raw files, caches and backups before expansion. Aim below 8 GB process memory initially. No benchmark or free-space check has run.

Propose Python 3.11 venv, TOML for settings, Requests for controlled retrieval, pandas/NumPy for typed tables, pytest for regression checks. Add HTML parsing only per source. Use PyMuPDF for page extraction subject to license review, pdfplumber for difficult layouts and local Tesseract only where necessary. Check Windows binaries and licenses before adoption. Scikit-learn handles sparse text and reproducible pipelines. Add XGBoost for comparison, SQLAlchemy for transactional SQLite access and Flask with bundled Bootstrap and Chart.js for offline presentation. Pin versions after Windows tests. Prioritize CPU pretrained FinBERT after lightweight checks.

Member 1 owns acquisition and extraction plus evidence annotation. Member 2 owns accounts, actions, labels and independent split checks. Member 3 owns text, fusion and models. Member 4 owns storage, UI and reports. Share annotation and evaluation across members to relieve Member 3. Each owner supplies tested API-ready records and documentation to relieve Member 4. Use reviewed branches and small changes when authorized. No concurrent module starts.

## Milestones and acceptance

For each module, first review the design, schema and configuration. Then provide independent PowerShell commands, input/output contracts, automated tests, a real-data walkthrough, error report, reproducibility notes and viva material. Run tests and inspect outputs with the student. Resolve defects, record limitations and update continuity documents before seeking next approval. Time estimates exclude waiting for approval.

| Module and effort | Dependencies and deliverables | Validation and exit condition |
|---|---|---|
| 1 Acquisition | Approved plan and source scope. Registry, calendars, manifest, raw documents, market and benchmark histories, coverage and quality reports. | Apply detailed checks below. Reconcile every expected slot and inspect actual files and rerun results. |
| 2 Extraction | M1 validated files. Page text, section JSON, tables, mapped statements, provenance, correction history and errors. | Sample across issuers, versions, scans where present and table types. Double-check signs, scale, dates, quarterly versus cumulative and consolidated scope against pages and XBRL. Report exact matches and section recall with denominators. Quarantine unresolved conflicts. Every accepted fact must trace to evidence. |
| 3 NLP | M2 sections. IPO and quarterly features, sentiment, risk, uncertainty, topics, forward-looking language and evidence report. | Deduplicate versions and overlapping passages. Double-annotate held-out sections, adjudicate disagreements, report agreement and per-class precision/recall/F1. Verify each flagged passage. Keep unreliable tags exploratory. Defer fitted TF-IDF to folds. |
| 4 Financial and market features | M1 prices/actions and M2 reviewed facts after M3 approval. Ratios, trends, market features, formula dictionary and quality report. | Hand-recompute revenue growth, net margin, drawdown and adjusted returns. Test zero denominators, sign changes, negative earnings, stale balances and missing history. Require matching units and dates, null reasons and no invented quarterly flows. |
| 5 IPO comparison | M2–4 evidence. Disclosures, objectives, utilization, comparison records and rubric. | Independently review each pilot status. Compare like periods and accounting bases. Require amount, scope, due date and observation for deadline judgments. Separate offer for sale from issuer proceeds. Unmeasurable claims and absent evidence remain distinct. |
| 6 Fusion and labels | M1–5 and approved timing rules. Versioned panel, isolated outcomes, cohort flow and split audit. | Hand-trace dates and both returns. Test weekends, holidays, month ends, revisions, ties and censored exits. Inject future records in isolated tests and require unchanged historical features. Require unique keys, zero temporal violations and an explicit sample review. |
| 7 Modelling | M6 adequacy approval. Baselines, logistic regression, tree, forest, SVM and XGBoost experiments, saved pipelines and logs. | Audit fold-local fitting, seeds, schema and class support. Reload artifacts and reproduce development predictions within declared tolerance. Freeze configurations before test access. Stop predictive work if evidence fails. |
| 8 Evaluation | M7 frozen candidates. Metrics, paired ablations, calibration, uncertainty and limitations. | Compare financial, market, text, financial+market, financial+text, all three and all plus comparison features. Remove IPO and quarterly text separately. Verify identical evaluation keys, purge dates and independent metric calculations. Publish all outcomes including weak baselines or null gains. |
| 9 Explanation | M8 reviewed results or approved descriptive fallback. Dated assessment, evidence links, completeness and limitations. | Reconcile linear contributions to log-odds or validate model-specific explanations. Check unavailable data and uncalibrated outputs suppress unsupported claims. Keep risk, quality and uncertainty separate. |
| 10 Application and handover | Reviewed upstream artifacts. Flask home, overview, IPO, quarterly, IPO comparison, assessment, company comparison, performance, management and PDF report pages. | Run offline with local assets, verify charts and reports against records, test invalid inputs, restricted administration, unsafe uploads and missing models. Rebuild from README in clean Windows environment. Require end-to-end tests and reviewed academic package. |

Expansion deferred until after MVP and separate approval.

Maintain a literature matrix, methodology and results chapters, test evidence, contributions, presentation and viva notes. Produce architecture, level 0/1 data flows, use case, activity, sequence, class, ER, ML pipeline and deployment diagrams as their designs stabilize.

## Module 1 implementation plan for approval

**Boundary.** Acquire and verify assets only. Content inspection confirms identity, period and usability. Financial extraction starts in M2. No collection has occurred.

1. **Freeze inputs.** Agree on reporting boundary, retrieval cutoff, market end, venue, benchmark candidates and manual access. Record source permissions, terms, retrieval method and redistribution restrictions. Check repository exclusions before storing files. Plan config/settings.toml, config/companies.toml, src/acquisition, scripts/collect_data.py, scripts/validate_data.py and tests only as each becomes functional.
2. **Define contracts.** A registry validator manages stable keys and dated identifiers. A calendar builder enumerates expected quarters from listing through the boundary and expected exchange sessions. Source adapters discover candidates. A fetcher and manual importer share a validator. A manifest writer preserves versions. A coverage auditor reconciles expected and observed records. Configuration controls timeouts, pacing, retry caps, paths and run cutoffs.
3. **Verify each issuer.** Cross-check SEBI filings, NSE/BSE notices and issuer relations pages. Capture every field in specification §7A with field-level source and verification date. Investigate Eternal name continuity, FSN brand/legal matching, One 97 regulatory disclosures and Swiggy history length. Check all four for splits, bonuses, acquisitions, accounting changes and suspensions. Store unresolved conflicts explicitly and block ambiguous price joins.
4. **Inventory before fetching.** Search SEBI for DRHP, updates, RHP, final and addenda separately. Check exchange results, announcements, integrated filings and issuer archives for original and revised consolidated quarterly results. Record standalone, annual, XBRL, proceeds reports and optional narrative separately. Check March quarter against annual filings. Do not assume every document class exists. Capture verified landing page and actual linked resource without constructing URLs.
5. **Collect safely.** Fetch permitted files with bounded timeouts, rate limits, capped exponential retries for transient errors and cached results. Stop on access restrictions. Stage partial files, resume only with verified remote identity and range support, otherwise restart safely. Validate response, size, MIME, signature, parser readability, issuer, period and type before acceptance. Quarantine mismatches. Hash bytes with SHA-256, retain mirrors and revisions, promote atomically and never overwrite raw evidence.
6. **Manual route.** From the official landing page select issuer, filing type and period. Save the original permitted file to a staging folder. Record the page, visible publication evidence, retrieval time and operator in an intake record. Import through the same checks. Record unavailable links or dates as missing. Never substitute filesystem timestamps for publication.
7. **Market reconciliation.** Seek official daily prices, sessions and corporate-action notices from listing onward and a matched benchmark history. Cross-check permitted secondary series against official samples around each discontinuity. Preserve raw OHLCV, distributions, factors and basis. Flag missing sessions, stale quotes, extreme jumps and unexplained symbol breaks. Do not fill suspended sessions or generate labels here.
8. **Publish a versioned run.** Keep data/raw by kind and issuer, data/manifests for inventories, data/validation for reports and logs for redacted events. Record run ID, configuration, source vintage, hashes and counts. Retry only unresolved work on subsequent runs and compare changes to the prior inventory.

### Planned file contracts

| Output | Key and required information |
|---|---|
| companies.csv and company_identifiers.csv | Stable company_id, §7A attributes, dated aliases, venue, security and source references. |
| financial_calendar.csv | Company + fiscal year + quarter, period bounds, expected status, actual public time, precision and source. Separate exchange session calendar. |
| documents_index.csv and raw IPO and quarterly PDFs | Unique document/version IDs, all §7F fields including source, dates, path, hash, byte count, HTTP and processing states. Link alternative sources and superseded versions. |
| corporate_actions.csv | Security + event reference, type, announcement and effective dates, terms, source and review status. |
| Stock and benchmark CSVs | Instrument + session + vintage, prices or index level, volume where applicable, adjustment basis, currency and provenance. |
| missing_documents.csv, dataset_coverage.csv | Issuer + period + kind, expected, verified, pending, blocked, missing, invalid or inapplicable with reason and next action. |
| data_quality_report.json and logs | Run totals, schema errors, duplicate/version counts, anomalies, severity, disposition and retry history. |

Explicit pandas schemas for every file. Use string identifiers including leading zeros, nullable Int64 counts, Float64 measurements, boolean flags and parsed datetimes with timezone-aware timestamps. Preserve original monetary strings and conversion metadata. Define null tokens explicitly. Preserve unknowns, including HTTP status for manual files.

### M1 validation and review gate

- Use isolated labelled synthetic fixtures for software tests only. Exercise missing IDs, alias overlap, fiscal rollover, malformed URLs, redirects to HTML, invalid MIME, corrupt PDFs, wrong issuer, duplicates, revisions, blocked access, interrupted transfers and manual intake.
- Round-trip empty and populated CSV columns through write, reload, update and reload with pandas FutureWarnings as errors. Require stable types, keys, leading zeros, timestamps and nulls. Check OHLC bounds, nonnegative volumes, positive index levels and valid action factors.
- Reconcile each expected company-period-kind to one coverage status. Report verified slots divided by eligible expected slots separately for required and optional assets. List exceptions and exclude inapplicable slots with reasons. Reconcile market gaps against sessions separately.
- Inspect actual IPO and earliest/latest available quarterly evidence per issuer, all exceptions and action boundaries. Repeat an unchanged run with no duplicate accepted records or changed raw hashes. Test a controlled update retaining prior versions. Require zero unexplained gaps or unresolved critical errors in accepted data.
- Present inventory, real files, test output, coverage and outstanding blockers for student reproduction. Missing essential histories require remediation or explicit scope review. A list of links cannot pass. Stop before M2.

## M1 delivery checkpoint · 21 December

Paytm is the proposed demonstration issuer. Source scripts are in the repository root for simple PowerShell execution. See MODULE1.md for actual paths and PROGRESS.md for measured coverage. Monthly ranges are descriptive evidence only. Daily data and approval remain outstanding.

## 22 December · M2 review gate

M1 pilot accepted. M2 generated a Paytm evidence page ahead of the 26 December review. Verify the separate quarter, six-month cash flow and balance-sheet examples. Further modules require student approval. December 31 remains a high-risk descriptive MVP deadline.


## 22 December 2026 | Module 3 pilot and market intake

M2 verified. Review the executed M3 pilot and M1 market supplement by December 26 using MODULE3.md and MARKET_INTAKE.md. Resolve release timing, export provenance, calendar and action evidence in parallel. M4 requires explicit approval. December 31 descriptive integration remains conditional on approvals and data verification. Defer predictive claims and extended validation.


## 22 December 2026 | Module 4

M3 approved as a descriptive pilot. M4 implemented for the December 26 review. Owner verification gates M5. December 31 descriptive integration remains conditional on later approvals. Release timing and full action coverage block predictive work.


## 22 December 2026 | Module 5

M4 accepted at 6297b23. M5 Paytm descriptive study executed for the December 26 review. Owner verification gates M6. December 31 integration remains conditional on approvals and evidence.
