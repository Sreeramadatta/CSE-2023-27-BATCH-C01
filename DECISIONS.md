# AI based stock investment assessment using IPOs and Financial Report analysis

## Research design for review

## 21 December 2026 provisional approval

Restricted to Eternal, FSN E-Commerce Ventures, One 97 Communications and Swiggy through Q2 FY2026–27. Preserve pre-IPO context. No expansion without explicit permission even after MVP. Approved six-month binary excess return against verified NIFTY 500 TRI if available, matched return conventions, point-in-time early fusion, separate outcomes, purged expanding windows, logistic and simple baselines, later forest/SVM/XGBoost, SQLite and offline Flask. Any changes require approval. Pretrained FinBERT is a core feasibility objective alongside lightweight baselines. Never force training. Label descriptive, exploratory and validated findings separately. Dates and pilot gate in ROADMAP supersede previous proposals. Details beyond this approval remain proposals.

### D1 · Question and contribution

At each Indian issuer's first public quarterly results release after listing and each subsequent quarter, can information then available from IPO documents and later disclosures improve prediction of six-month benchmark outperformance over financial and market data alone? Separately, which measurable IPO objectives can be reconciled to subsequent evidence?

[Hanley and Hoberg (2010)](https://business.lehigh.edu/sites/default/files/2019-08/3%20hanley_hoberg_rfs_2010.pdf) distinguish standard and informative prospectus language. Text analysis alone is therefore a weak novelty claim. Investigate whether linked Indian proceeds evidence, changes in risk language and separate IPO versus quarterly text contributions add value under chronological testing. Before claiming a gap, compare published Indian and international studies by market, vintage, sample, label, timing, splits and findings. This is an initial lead, not a systematic review. Prediction cannot establish that disclosures caused returns.

### D2 · Population and evidence threshold

Pilot Eternal (formerly Zomato), FSN E-Commerce Ventures (Nykaa), One 97 Communications (Paytm) and Swiggy as specified, pending independent verification. A purposive group with unequal histories and repeated IPO text cannot establish generalization. Even four full five-year histories would yield only 80 quarterly rows before censoring, with four independent issuer identities and shared market shocks.

After validating the pilot, enumerate historical main-board IPO cohorts from issue records, including failed performers, suspensions and exits. Define listing years, exchanges, security types, financial-sector treatment and exclusions before inspecting returns. Keep a flow table by cohort, sector and exclusion reason. Avoid selecting current index members or requiring survival to the cutoff. Compare missing-document rates by cohort and issuer. Reserve the final period before exploratory modelling.

For capacity planning, investigate 50–100 issuers with 8–12 mature observations each (400–1,200 rows if available). This is a workload scenario, not a minimum or power calculation. Prioritize more issuers and independent calendar periods over more rows per issuer. For scale, even independent accuracy near 50% would need about 385 test outcomes for a nominal 95% margin of ±5 percentage points (1.96² × 0.25 / 0.05²). This says little about power for paired model differences under clustering.

Before M7, on development data, count distinct firms, non-overlapping windows, both classes per fold and losses to purging. Specify a meaningful Brier improvement and acceptable interval width with the guide. Estimate precision of paired differences by resampling firms and contiguous time blocks spanning at least the horizon, checking longer blocks. Use learning curves and precision to propose expansion or narrower claims. Require multiple usable validation periods, both classes for fitting and adequate independent blocks for inferential claims. If unsupported, report descriptive pilot results and defer unsupported modelling or inference. Never choose the sample by final test performance.

### D3 · Information clock

Investigate periods through 30 September 2026 (Q2 FY2026–27). Separately freeze an evidence cutoff and last verified market session. A September period may be announced later. Define a company-quarter by stable issuer and period end. Prefer original consolidated results. Anchor once to first verified eligible public dissemination, retaining revisions as new versions for later snapshots only. Record source, timezone (Asia/Kolkata), precision and retrieval time. Date-only evidence becomes usable at local day end. Unknown release dates block historical use. Later presentations cannot be backfilled.

Freeze features at that event, using only completed market sessions strictly before the event and inputs with public availability at or before it. Require listing by assessment. For pre-listing periods reported later, flag separately and propose excluding periods ending before listing. For simultaneous releases keep distinct documents and one snapshot. Never use current restated comparatives or future adjustment factors as historical inputs. Record maximum input time per feature and version all corrections.

### D4 · Outcome

Propose entry at the close of the first scheduled exchange session on a later local date than assessment, even for morning releases. This conservative delay sacrifices immediacy but gives date-only filings a reproducible rule and aligns with index closes. Exit at the first scheduled session on or after entry plus six calendar months, clipping invalid month days to month-end. Use the same dates for both series. Missing quotes are exceptions to investigate, never silently rolled forward. Closings are measurement conventions, with no guarantee of execution.

Let S and B be positive, consistently constructed stock and benchmark total-return levels at entry e and exit x. Define

- R_stock = S(x)/S(e) − 1 and R_market = B(x)/B(e) − 1.
- D = R_stock − R_market. Y = 1 when D > 0, otherwise 0 including exact ties. Compare before display rounding.

The difference measures the percentage-point advantage on equal initial capital. It removes the common benchmark return without controlling for beta, sector or tail losses. A falling stock can outperform. Retain D to show magnitude. A probability describes frequency of beating the index, never expected profit. Avoid ratio-derived scores. Freeze any alternative horizon (3/12 months), positive hurdle or neutral band before evaluation.

Prefer broad NIFTY 500 TRI over a narrower large-cap comparison, subject to permitted historical coverage. [Nifty Indices explains dividend treatment](https://www.niftyindices.com/resources/index-concepts/total-return-index). Verify reinvestment basis, splits, bonuses and distributions independently. Do not adjust twice. If TRI is unavailable, seek approval for matched price returns excluding dividends on both sides or another documented benchmark. No silent substitution.

Pending horizons remain eligible for inference only. Separate missing data and terminal events from immature labels. For delistings investigate documented proceeds and timing, propose cash held to exit where justified, otherwise flag unresolved and report attrition and sensitivity. Never infer a total loss from a disappearing ticker.

### D5 · Evaluation protocol

- Partition by calendar time across all firms. Lock a terminal test span with mature outcomes. For every expanding split require training label availability strictly before the first validation assessment, including any delayed outcome evidence. Purge intersecting windows and apply the same rule between selection, calibration and test. Use distinct non-overlapping evaluation blocks or account for overlap in uncertainty. Random splits and fixed row gaps are unsafe on irregular panels.
- Fit vocabulary, imputation, missingness rules learned from data, scaling, feature selection, dimensionality reduction, class weighting or resampling and tuning within inner chronological training folds. Fit calibration on later disjoint development predictions with matured outcomes. Never tune on the test set. Archive split IDs and predictions. Audit pretrained checkpoint dates and corpus exposure before historical claims.
- Exclude identifiers, filenames, URLs, target fields, forward returns and outcome availability flags from inputs. Mask issuer names, inspect persistent text fingerprints and repeat on firms absent from training while preserving time order. Known-company forecasting and unseen-company transfer answer different questions.
- Start with compact early fusion, regularized logistic regression, training prevalence, majority and lagged relative momentum baselines. Define momentum from trailing six-month excess sign with training prevalence fallback when history is short. Compare bounded trees, forest, scaled SVM and XGBoost as specified where feasible. Avoid tuning many models on few folds. Compare probability models by paired Brier loss (mean squared probability error), balanced accuracy for fixed classification rules and calibration against prevalence. Uncalibrated margins support ranking only. Freeze the primary contrast financial + market + text versus financial + market, with identical rows and budgets. Separate comparison features to avoid counting text twice.
- Report support, confusion matrix, accuracy, precision, recall, F1, MCC, ROC-AUC, PR-AUC and reliability plots where defined. Flag undefined metrics explicitly. Report variability by issuer and time, include null or negative findings and label secondary analyses exploratory. With sparse calibration evidence suppress probability and category claims. No profitability inference without portfolio rules, costs and execution modelling.

### D6 · Scope tensions requiring review

The specification conditions training on sample adequacy but also requests model comparisons, explanations and a full UI. Approve a descriptive fallback explicitly if needed. It cannot satisfy predictive completion criteria. Binary outcomes do not define three user-facing categories. Defer category cutoffs pending calibrated validation. Quarterly statements may lack narrative, balance sheets or cash flows. Keep missingness and staleness visible. An intended use of proceeds is distinct from a timed commitment. A business strategy alone cannot support a failure label. The proposed MVP in ROADMAP stages required features without removing them from the full specification.

## M1 implementation notes · 21 December

Used installed Python 3.13.1 in an isolated environment. Paytm prioritized because the issuer archive covers 20 consecutive reporting periods. Keep distinct prospectus copies but count one analytical slot. Separate monthly market ranges from daily prices and keep the NIFTY 500 TRI requirement unchanged. No predictive labels or trading conclusions.

## 22 December 2026 · Extraction decisions

Keep M1 immutable. Use local PyMuPDF for word positions and page rendering, with Windows English OCR only for sparse nonblank pages. Keep candidate values separate from visual checks. Normalize to exact INR except INR per share. Preserve comparatives in raw table evidence. Never treat cumulative or snapshot figures as quarterly flows. Use the SEBI Paytm prospectus as the first indexed offer copy. Retain the issuer variant for inspection. No approved target, validation or cohort changes.

## 22 December 2026 - Official title correction

The project owner approved the following exact title for all modules, reports and the final web application. Preserve its spelling and capitalization.

AI based stock investment assessment using IPOs and Financial Report analysis


## 22 December 2026 | Module 3 pilot and market intake

Use a bounded, descriptive CPU FinBERT sample, Loughran-McDonald 1993-2025 and demonstration-only corpus TF-IDF. Keep release types separate, missing narrative null and all predictive clearance false. Fit any future vocabulary within training folds. For the market supplement retain gross TRI, net TRI and PRI separately. Exclude unreliable delivery percentages. No adjustment inferred from price breaks. No methodology change or authorization for M4.


## 22 December 2026 | Module 4

M4 retrospective rows are never cleared for prediction. Isolate annual reports and six-month flows. For descriptive charts use 21 and 63 observed sessions and PRI for price comparisons. NSE lists Nykaa 5:1 bonus ex 2022-11-10, superseding the pending M1 ex-date note. Apply only as of that event. See MODULE4.md for sources. Gross TRI remains the approved provisional target benchmark. No weights or targets created.


## 22 December 2026 | Module 5

M5 distinguishes observed changes, deployment in progress, insufficient evidence and unmeasurable language. No deadline verdict. Keep original and updated net proceeds separate, exclude OFS, preserve the FY22 conflict and apply September amendments only to the later evidence. No predictive clearance.
