# AI based stock investment assessment using IPOs and Financial Report analysis

## Module 5 · IPO disclosures and subsequent performance

[Open the offline comparison](data/module5/review.html). Run these commands from the project root with the existing local datasets. The builder uses the standard library and does not alter earlier modules.

~~~powershell
.\.venv\Scripts\python.exe module5.py
$temp = ".venv/pytest-m5-" + [Guid]::NewGuid().ToString("N")
.\.venv\Scripts\python.exe -m pytest -q -W error::FutureWarning --basetemp $temp -p no:cacheprovider
Start-Process .\data\module5\review.html
~~~

### Evidence contract

The analysis is retrospective through September 2026. It uses M1 listing dates, M2 cached page text and verified pre-IPO rows, M3 primary document identities and M4 financial evidence, annual context and IPO excerpt inventory. m5_sources.csv pins eight Paytm PDF versions for page-specific rules. The builder validates original bytes, checks unique text anchors and cross-checks FY26 annual revenue and PAT against M4. New page readings supplement M2 locally and do not promote its unreviewed records. Quarterly comparisons reuse upstream reviewed data. Keep the data tree with the dashboard for offline PDF navigation.

The cover date is 11 November 2021 and the recorded prospectus publication date is 15 November. Listing followed on 18 November. Neither period ends nor cover dates substitute for dissemination timestamps. Unresolved dates remain blank. No comparison has predictive clearance. Future information must never be joined back to earlier assessments. Revised terms appear only in the September observation. Changes in group scope, accounting presentation, inflation and business mix limit comparability. No causal inference or performance rating is supported.

### Outputs under data/module5

- ipo_disclosures.csv maps comparison IDs to prospectus passages, plus three offer records. A single passage can support multiple comparisons. Text is whitespace-normalized. For combined ratios the two component lines are separated by a vertical bar.
- ipo_objectives.csv contains nine narrative or allocation assessments, including original planning window and explicit deadline_judgment false. These are reviewed case selections, not a complete inventory of all commitments.
- performance_comparison.csv contains seven annual indicators, five same-season comparisons and nine narrative or spending rows. Prefixes ipo_ and actual_ identify source document IDs, SHA-256, local and remote paths, physical PDF pages, excerpts, period ends and publication metadata. Change is observation minus baseline, in percentage points for percentages. No subtraction of spending against an amended plan.
- proceeds_utilization.csv holds seven consolidated cumulative totals (T) and the latest object rows A ecosystem, B initiatives and partnerships, C general purposes. Never sum totals across dates or add object rows to T. Money fields use INR crore. Source INR million divided by ten. Dashes remain missing. The utilization percentage uses each filing's own net amount. A dash for unused funds is accepted in reconciliation only when deployed equals the stated base.
- disclosure_evidence.json includes detailed evidence for expense transfer, amended terms, FY22 conflict and offer structure. coverage.csv counts M4 candidate excerpts, reviewed comparisons and report facts by issuer. Candidate counts are not unique promises.

### Decision rubric and manual checks

Observed means a sourced historical difference, management statement or spending observation. In progress requires evidenced cumulative deployment and a positive residual under the latest applicable terms. Not measurable means the selected statement lacks a defined test or horizon. Insufficient evidence means a relevant metric lacks comparable inputs. No achievement verdict is assigned. Such a judgment would require a specific commitment, matching scope and units, due date, amendments and an appropriate observation. No independently testable deadline commitment was established in the selected sample.

1. Prospectus pp. 289–290, March 2021 column, and FY26 annual pp. 264–265, March 2026 column. Compare consolidated annual revenue, PAT and net margin (100 × PAT / operating revenue). Growth uses each filing's prior annual revenue, FY20 and FY25 respectively. Loss to profit uses a rupee difference. Current ratio is current assets divided by current liabilities. The borrowings dash and missing common operating-profit definition prevent numerical conclusions. June 2021 quarter revenue is separately matched to subsequent full June quarters starting after listing.
2. Prospectus pp. 127–128. Exclude selling shareholders' proceeds. Gross 8,300 less estimated expenses 186.6 gives 8,113.4 crore. No annual spending quotas. FY22 p. 270 shows 1,974 versus 1,977 million for general purposes. The grand total reconciles with the balance. Preserve the discrepancy and omit early object splits. FY24 p. 402 reports 60 million unused issue costs transferred to general purposes. Net proceeds rose to 8,119.4 crore, later shown to whole crores.
3. September 2026 consolidated notes pp. 9–10. Used 4,300 + 514 + 1,819 = 6,633 crore. Unused 1,486 brings the total to 8,119. The 1,686 crore outstanding on 1 July became fungible across A and B through 31 March 2029. This limits direct assessment against the original FY2027 intention.
4. Prospectus pp. 38 and 40 versus FY26 p. 6 and September p. 10. Management's profitability language and the bank relationship update are issuer statements. Neither sustainable profitability nor a quantified realized loss follows automatically. The inclusion mission on p. 166 lacks a defined inclusion test. Acquisition strategy and fixed asset intentions on p. 127 have no supplied threshold.

### New pilot evidence

Refresh M1 through M4 first. The same-season matcher handles all four IDs when reviewed consolidated pre-IPO and subsequent revenue rows exist. Tests use synthetic fixtures for the three pending issuers. New annual statement layouts, proceeds terms or amendments require source review, a version pin and explicit page mappings. Do not reuse Paytm column positions across issuers. The seven-date proceeds series is a fixed case study. Review new disclosures before extending it. Reproduce and compare the outputs, inspect source links and review each classification independently.
