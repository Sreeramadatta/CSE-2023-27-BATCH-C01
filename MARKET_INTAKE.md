# AI based stock investment assessment using IPOs and Financial Report analysis

## Module 1 supplement · 22 December 2026

From the project root run the following in PowerShell. The existing environment suffices. No network calls or downloads are required.

~~~powershell
.\.venv\Scripts\python.exe market_intake.py E:\SRIT\Market_Data --cutoff 2026-12-21
Start-Process .\data\market_intake\2026-12-21\review.html
~~~

Use English month names. The cutoff is the intended last trading date. Use a separate input tree for later vintages and pass a new cutoff. The command rescans all CSV files and refreshes derived reports for that cutoff. Preserve those reports before changing the inputs for the same cutoff. Original files are read only. Byte copies under data/market_intake/snapshots are named by SHA-256 and verified. To replay a vintage, copy each snapshot to its manifest relative path under a new input root, excluding monthly_reference. Confirm the reference hash under data/market matches before running. Compare report hashes with Get-FileHash. These artifacts supplement the earlier acquisition report. They do not replace its registered sources.

### Audit contract

- Six parent directories use the exact series keys in coverage.csv. Annual index files end in _YYYY.csv. UTF-8 CSV, optional BOM, exact headers after trimming. Unexpected schemas stop the run. Dates use DD-Mon-YYYY for shares and DD Mon YYYY for indices. Validate EQ, historical symbol, registry listing date, year and cutoff. Check source order, price envelopes, positive levels, Indian or international digit grouping, integral quantities, turnover versus average price within 0.01 and delivery percentage within 0.01 percentage point. Delivery percentage disagreements alone are advisory and the percentages are excluded from daily.csv.
- manifest.csv has the 19 relative paths and one local monthly reference, byte counts, SHA-256 and daily row spans. daily.csv uses text series, original symbol, ISO date, decimal OHLC, nullable decimal net_tri and previous_close, nullable integer volume, file and one-based CSV record including header. TRI close is Total Returns Index. Net Total Return Index remains separate. Index levels are points. Shares retain quoted prices. No adjustment, imputation, outcomes or predictive clearance.
- Identical repeated rows collapse, conflicting dates are excluded. Inspect issues.csv even after a successful execution. Gaps in coverage.csv compare each series with the union of supplied dates from its listing plus boundary dates. This retains special sessions and cannot find omissions common to all sources. No official calendar reconciliation yet. Previous-close breaks and absolute level changes above 25% are review triggers only.
- monthly.csv compares Paytm monthly maxima, minima and summed quantity against the existing report-derived reference, with PDF links and physical pages. Exact decimal comparisons preserve differences. The monthly source is a secondary check subject to extraction and rounding error.

### Observed exceptions

All six series end 21 December 2026. No rejected records or duplicate dates. For 11 September 2026 check all four delivery fields against original exchange reports. Paytm February 2022 low 771.15 versus 771.2 and March high 817.45 versus 817.5 are consistent with rounding to one decimal. All 29 monthly volumes agree. Nykaa falls from 1060.30 to 188.25 on 10 November 2022. Registry evidence covers bonus allotment only. Confirm ex-date, factor and other actions before any adjustment. Obtain original export URLs, retrieval dates, adjustment conventions and authoritative session calendar. File hashes establish local integrity only. Raw stock closes and NIFTY 500 TRI cannot yet support a consistent total-return comparison.
