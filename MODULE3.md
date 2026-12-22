# AI based stock investment assessment using IPOs and Financial Report analysis

## Module 3 · Evidence-linked narrative analysis

This is a bounded descriptive study of filing language. It does not predict returns or measure business risk. Open [review.html](data/module3/review.html) with the local data directory intact. No server, CDN or external font is needed.

### Windows execution

Open the repository root in VS Code and use the existing Python 3.13 environment. requirements-module3.txt locks the combined environment. Only if restoring the environment, use `.\.venv\Scripts\python.exe -m pip install -r requirements-module3.txt`. Use a fresh pytest directory for each run.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe module3.py --cap 8 --limit 192 --batch 4 --threads 4
$temp = ".venv/pytest-m3-" + [Guid]::NewGuid().ToString("N")
.\.venv\Scripts\python.exe -m pytest -q -W error::FutureWarning --basetemp $temp -p no:cacheprovider
Start-Process .\data\module3\review.html
```

Asset acquisition and the live smoke test are separate from the offline report. For a new workstation with permitted network access, first run these in order, then run the commands above.

```powershell
.\.venv\Scripts\python.exe nlp_assets.py
.\.venv\Scripts\python.exe nlp_inputs.py
```

A failed download must be resolved before a real smoke test. Check data/module3/assets for config.json, tokenizer_config.json, special_tokens_map.json, vocab.txt, the single model weight file and checkpoint.json. A missing smoke.json leaves the report without model scores. Header-only FinBERT CSV means unavailable, never neutral. Restore the matching assets and run the smoke test before rerunning Module 3. Do not paste access tokens into source files.

### Inputs and workflow

1. nlp_inputs.py joins M2 coverage and IPO disclosure tags to the verified M1 manifest on document ID and checks the stored hash agreement and physical page sequence. Each original evidence span is matched to the corresponding M2 clean.jsonl page. Original here means before M3 normalization. Keep M2 raw page records and PDFs for independent inspection.
2. Analyze primary final prospectuses only. Exclude draft and RHP versions and alternate copies. Eligible quarterly and annual filings retain separate document IDs. Keep release-specific features separate even when period ends coincide. No inference of release dates from period ends. All rows are held from predictive use, including known catalogue or date-only evidence pending validation.
3. nlp_text.py selects risk, business, object and proceeds tags using the IPO index. Annual headings include management discussion, performance and management letters. Quarterly candidates prioritize consolidated notes. Exclude recognizable standalone notes, numerical statements, administration, short rows, boilerplate and damaged fragments. Rule filters are fallible. Preserve punctuation, currency, numbers and negation. Join wrapped lines within a page, repair alphabetic line-break hyphens and omit sparse or Windows OCR pages from automatic scoring. No crossing page boundaries. Two-column extraction, embedded OCR errors, abbreviations and truncated passages remain concerns.
4. Select 12–100 word sentences with financial cues. Deduplicate within filing after case and punctuation normalization. Round-robin across available sections and pages, favoring earlier pages. At most eight passages per annual report or prospectus and four per quarter by default. Unselected pages are outside the demonstration. Selection is not a random sample. Repeated statements across disclosures retain their own dates and share a content identifier. Never count repeated disclosures as independent events. Review chart counts distinct chunk texts per filing type.
5. The [Loughran–McDonald Master Dictionary](https://sraf.nd.edu/loughranmcdonald-master-dictionary/) 1993–2025 CSV is free for academic research. Commercial use requires separate licensing. Pinned SHA-256 e2d1328682bab7d2187684fb9f5420bb730401c9eefc00daf835edd203f4859d. Count exact case-insensitive English words with a positive category flag. Ignore flags for removed words. Denominator includes all English word tokens, even those absent from the dictionary. Category ratios are hits divided by tokens. LM polarity is positive minus negative counts divided by tokens. Exact matching cannot interpret negation. The dictionary vintage is newer than many filings and requires a separate historical suitability review.
6. Risk rules are project-authored regexes in RISK. Regulatory includes RBI and compliance, competition includes market share, operational includes disruption and fraud, financial includes impairment and losses, liquidity includes cash flow, legal includes litigation, reliance includes third parties, uncertainty includes may not. These are literal mentions and can overlap or describe favorable outcomes. They are not validated risk levels.
7. scikit-learn TF-IDF fits one exploratory corpus of nonempty selected documents. Lowercase English unigrams and bigrams, built-in English stop list only for keywords, at most 1,500 features, smoothed IDF and L2 normalization. Export ten highest weights per filing. This vocabulary must never be used in predictive validation. Rebuild from training passages inside each chronological fold and only transform the held-out texts.
8. finbert_cpu.py uses [ProsusAI/finbert](https://huggingface.co/ProsusAI/finbert) under the model card's [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) terms. Attribution belongs to ProsusAI. Do not redistribute weights as project source. The checkpoint is English financial statement sentiment, with domain transfer uncertainty for Indian filings. The official config maps 0 positive, 1 negative and 2 neutral. Verify the actual mapping at runtime. The implementation uses CPU evaluation mode, inference mode and softmax. One sentence per input, split long inputs by WordPiece offsets without overlap, reserving special tokens. Limit by tokenizer, model maximum 512 and requested cap. No silent truncation or training. Cache each inference by model, revision and input IDs.
9. module3.py aggregates arithmetic mean probabilities and fractions of argmax labels over valid chunks per release. Model polarity equals mean positive minus mean negative probability. Blank probability denotes missing inference. Dictionary counts use pooled selected tokens per document. Risk counts use the selected narrative. No sentiment is propagated from one filing to another. A company-period row denotes one release vintage of one type. Before future modeling, choose versions by independently verified publication time and keep annual, quarterly and IPO channels separate.

### Outputs and schemas

All generated files are under data/module3 and ignored by Git. UTF-8 CSV uses string IDs and ISO date fields, integer counts and page numbers, decimal ratios, True/False flags and empty nullable cells. Read IDs as strings and preserve nulls. Full column names are included as headers.

- coverage.csv and issues.csv account for all input rows, candidate counts, excluded pages, missing dates and exclusions.
- provenance.csv stores PDF path, source URL, digest, publication fields, release status and period identity. passages.csv stores original and cleaned evidence, content IDs, source pages and sections. Join on document_id.
- dictionary.csv contains five category counts and ratios per passage. risk_indicators.csv is a sparse list of matched rules and supporting terms. tfidf_demo.csv contains exploratory weights.
- finbert.csv holds text, passage and chunk IDs, token count excluding special tokens, physical page, section, model revision, probabilities and label. smoke.json is reserved for a live run.
- document_features.csv, ipo_features.csv and period_features.csv separate release types. Page and section coverage describe selected evidence only. Counts of zero for analyzed text differ from missing narrative.
- validation.json contains measured coverage. last_run.json records process observations. manual_inspection.csv links the qualitative sample to individual evidence. Review the supplied nlp_review_sample.csv readings as inspection notes, never as training labels or an accuracy benchmark.

### Updates, resources and validation

For new pilot filings, first obtain M1 verification and refresh M2. Rerun module3.py. Text selection rereads the small cached M2 corpus and descriptive terms are refitted because corpus membership changed. No PDFs are re-extracted. The inference cache reuses identical model inputs. Keep up to four CPU threads on the Ryzen 7 laptop. Lower batch size if memory is tight. Model loading incurs more memory than the dictionary-only path. Budget several GB for the environment, weights and caches. Do not mix outputs from different revisions.

Routine tests use synthetic text and a mocked cache and also check local M2 provenance. Actual inference must be checked separately using the live smoke run. For scientific evaluation collect independent human annotations, adjudicate disagreements and report per-class metrics on untouched passages. Four companies and this purposive sample do not establish generalization. No investment labels or classifiers are created.


## 22 December 2026 | Module 3 pilot and market intake

The live CPU smoke test on Paytm prospectus pages 38 and 127 yielded negative 0.90935 and positive 0.75997 respectively. Config and vocabulary response headers identified revision 0bc2ac10dda6929bcb1f77ccc43c7ec5c424f031. Tokenizer metadata was transcribed from official JSON. The safetensors digest is a local integrity pin from the official main download, without independent upstream digest confirmation.

First inference run took 39.02 s with 754.4 MiB peak and four reused chunks. Cached run took 20.83 s with 374.4 MiB peak and 140 hits. Twelve CSVs, validation.json and review.html reproduced byte for byte. 4,326 pages screened, 106 selected. All four prospectuses contributed eight passages each. Five Paytm annual reports contributed 40 and 17 quarters contributed 68. No usable narrative for March 2022, September 2023 and June 2024 quarters. 24 of 29 eligible documents lack publication dates. Across occurrences 44 positive, 21 negative and 75 neutral. Seven qualitative examples include two mixed readings classified neutral. No independent annotated test set.
