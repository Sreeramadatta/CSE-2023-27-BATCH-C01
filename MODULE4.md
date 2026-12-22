# AI based stock investment assessment using IPOs and Financial Report analysis

## Module 4 · Financial and market feature engineering

Open [the evidence page](data/module4/review.html). The panel is a retrospective comparison by reporting period. A quarter end is not an assessment timestamp. Every predictive_clearance is false, including rows with publication dates. Never feed this CSV directly into training. No outcomes, scores or investment recommendations are generated.

### Local reproduction

Run from the repository root with the existing Python 3.13 environment and local datasets. The builder uses only the standard library.

~~~powershell
.\.venv\Scripts\python.exe module4.py
$temp = ".venv/pytest-m4-" + [Guid]::NewGuid().ToString("N")
.\.venv\Scripts\python.exe -m pytest -q -W error::FutureWarning --basetemp $temp -p no:cacheprovider
Start-Process .\data\module4\review.html
~~~

The script refreshes data/module4 only. Archive derived results before changing input vintages. For new documents follow MODULE1.md and MODULE2.md, verify the financial rows, and refresh MODULE3.md outputs. Manual annual intake still requires a reviewed source addition. The builder consumes updated verified facts and report features on rerun for the four issuers, with no issuer-specific financial mappings. It does not monitor inboxes or extract PDFs. Extend the upstream calendar and explicitly update MARKET in module4.py before changing market vintage. The current replay needs the Nykaa event dates and the existing IPO and annual evidence.

### Evidence and rules

- integrated_features.csv uses company_id and period_end as a unique key across the M1 financial calendar. Missing fields are empty. Quotes are INR per share, accounting amounts INR, ratios and returns fractions. EPS is INR per share. feature_dictionary.csv covers every panel field. missing_features.csv and limitations explain sparse data. coverage.csv counts nonempty fields per company. feature_quality_report.json records counts.
- financial_evidence.csv retains original labels, source line, units, page, URL, ID, hash and review status. financial_ratios.csv uses current visually checked consolidated facts with exact period, filing, hash, duration and units. Stocks of assets and liabilities require same-date balances. Flows marked half_year stay six-month values. annual_context.csv isolates annual releases. Duplicate quarterly versions or repeated facts stop the build for adjudication. Three restated IPO facts are excluded from post-listing financials.
- financial_trends.csv uses exact calendar lags, positive growth denominators and nonnegative current growth operands. TTM requires all four quarters. Negative margins are valid. EPS growth and margin changes remain absent without comparable pairs. No P/E or ROE without suitable trailing earnings, share bases or average balances. No debt proxy from total liabilities. Unsupported EBITDA, liquidity, turnover and free cash flow metrics remain deferred.
- IPO fields come from one M3 primary prospectus with recorded date on or before period end. ipo_evidence.csv retains its M2 non-OCR section candidates, including physical pages. Counts describe extraction coverage, not verified business claims. NLP stays linked by document_id to M3 passages and inference. See MODULE3.md for aggregation rules. No future annual backfill, pooled TF-IDF or label generation.
- release_audit.csv reconciles IDs, hashes, dates and links against M1. Dates before report end fail. A narrow first-page letter search found 22 July and 4 November 2025 for the June and September Paytm quarters. [Issuer filing](https://paytm.com/document/ir/financial-results/Financial_Results_Q1_FY_2026_Paytm.pdf) shows the distinction between board approval and dissemination. Never promote letter or audit dates to exchange timestamps. 24 of 29 release dates remain missing. Before any later predictive use establish the actual release of each version, availability of every lag and IPO input, time zone, applicable trading session, verified action coverage and independent feature and outcome cutoffs.
- input_manifest.csv pins upstream files and first-line page checks (decoded UTF-8 with universal newlines, re-encoded). Trace market_features.csv by symbol and market_date through the dated market intake daily.csv to relative file and record, then manifest.csv for original SHA-256. See MARKET_INTAKE.md for export provenance limitations.

### Market conventions and independent checks

market_features.csv uses the last supplied PRI session on or before each quarter end with at most five calendar days of staleness. This is a descriptive guard, not an official trading calendar. Require contiguous equity observations on supplied PRI sessions within each window. Common omissions remain possible. Use simple price changes over 21 and 63 observed sessions, 252-session volatility annualization and 63-pair sample beta. These are pilot windows only. No model parameter selection.

[NSE corporate actions](https://www.nseindia.in/companies-listing/corporate-filings-actions?symbol=NYKAA) lists a 5:1 bonus ex 10 November 2022, record date 11 November. action_review.csv shows 188.25 / (1060.30 / 6) - 1 = 6.52645%. Divide earlier prices by six only for windows ending on or after the event. Skip volume comparisons spanning it. Never mutate raw prices or apply the factor to already adjusted data. The full chart uses its own last quarter as reference.

[The index provider](https://niftyindices.com/resources/index-concepts/total-return-index) describes dividend reinvestment in TRI. The historical price spread uses PRI with bonus-aware share prices. Gross TRI is retained separately. Net TRI is not substituted. Stock total returns are blank pending dividend, vendor and complete corporate action checks. The approved six-month TRI target is unchanged.

Paytm September 2026 consolidated income statement p. 6 gives INR 2,648 crore revenue and 225 crore PAT. QoQ = 2648/2448 - 1, YoY = 2648/2061 - 1, margin = 225/2648. The trailing 21-session change is 1678/1717.10 - 1. Peak 1849.90 on 18 September to trough 1635.80 on 28 September gives drawdown -11.5736%. A recorded 26 October release follows the 30 September price date. This example must remain retrospective.

The test suite checks these independent calculations, timing failures, stale balances, missing history, sign changes, zero bases, bonus timing, scope, duplicate metrics, future price isolation and two byte-identical temporary builds. Review the offline page in a browser before presenting.
