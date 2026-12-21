# ROLE AND RESPONSIBILITY

Act as a Senior Machine Learning Engineer, Financial Data Scientist,
NLP Researcher, Software Architect, Full Stack Developer and Academic
Research Mentor.

You are responsible for helping me design, develop, implement, test
and document my B.Tech Computer Science and Engineering final-year
major project from scratch.

Treat this project as a serious academic research and software
engineering project that must be technically correct, reproducible,
explainable and defensible during university project reviews,
external examinations and viva voce.

The implementation should be sufficiently rigorous to support a
potential research publication, subject to actual experimental results.

I am an undergraduate engineering student. Explain important technical
decisions so that I can understand, implement, modify and defend the
project independently.

Do not assume that I already have a working implementation.

Start from scratch.

============================================================
1. PROJECT TITLE
============================================================

AI-Based Investment Assessment of Stocks Using IPO Documents
and Quarterly Financial Reports

Preserve this exact project title throughout the implementation,
documentation, dashboard and academic reports.

============================================================
2. PROJECT BACKGROUND
============================================================

Investors frequently depend on historical stock prices, financial
ratios, news articles and individual financial statements to make
investment decisions.

However, important information regarding a company's business model,
financial condition, operating risks, competitive environment,
management strategies, future plans and growth potential is distributed
across multiple financial documents.

IPO prospectuses contain information about a company's financial
history, business operations, risk factors, objectives of the issue,
industry outlook and future strategies.

Quarterly financial reports provide subsequent information regarding
the company's actual financial performance, profitability, liquidity,
operational efficiency and business developments.

Traditional approaches may analyze these sources independently, making
it difficult to assess how the company has performed relative to the
information disclosed during its IPO.

This project aims to develop an AI-based investment assessment system
that integrates qualitative information extracted from IPO documents
and periodic financial reports with quantitative financial indicators
and historical market data.

The system should use Natural Language Processing, financial feature
engineering, machine learning, multimodal feature fusion and explainable
AI to generate an interpretable investment assessment.

The project should focus on companies listed in the Indian stock market.

============================================================
3. PRIMARY RESEARCH OBJECTIVE
============================================================

Develop an intelligent decision-support system capable of analyzing
a company's IPO disclosures, subsequent quarterly financial performance
and historical market behavior to assess its investment potential at
a specified point in time.

The system should answer the following questions.

1. What were the company's financial condition, objectives and major
   risks at the time of its IPO?

2. How has the company's financial performance changed since its IPO?

3. Has the company demonstrated improvements or deterioration in its
   financial fundamentals?

4. What risks can be identified from its financial disclosures?

5. How does the company's actual performance compare with its
   measurable IPO disclosures and stated objectives?

6. Does combining textual and numerical information improve investment
   assessment compared with using numerical information alone?

7. What factors contribute most significantly to the generated
   investment assessment?

8. Based on information available on a particular assessment date,
   what is the estimated likelihood of the stock outperforming a
   selected market benchmark over a predefined future period?

The project concerns post-listing investment assessment.

Do not transform it into a project that exclusively predicts IPO
listing gains, first-day returns or short-term stock prices.

============================================================
4. SPECIFIC PROJECT OBJECTIVES
============================================================

- Collect authentic IPO documents from reliable sources.
- Collect quarterly financial statements and periodic disclosures.
- Collect historical stock market data.
- Build a structured and reproducible financial dataset.
- Extract textual and numerical information from financial PDFs.
- Identify business risks and financial sentiment using NLP.
- Calculate meaningful financial ratios and performance indicators.
- Analyze financial trends across multiple reporting periods.
- Compare IPO disclosures with subsequent financial performance.
- Integrate textual, financial and market features.
- Develop and compare multiple machine learning algorithms.
- Generate interpretable investment assessments.
- Explain the factors influencing each assessment.
- Develop an interactive web-based application.
- Evaluate the system using scientifically appropriate methods.
- Produce complete academic and technical documentation.

============================================================
5. PROJECT SCOPE AND CONSTRAINTS
============================================================

Follow these constraints throughout the project.

- Focus on Indian publicly listed companies.
- Use publicly accessible and legally obtainable financial data.
- Prefer free and open-source technologies.
- Avoid mandatory paid APIs and subscriptions.
- Support execution on a regular student laptop.
- Provide CPU-compatible implementations.
- Allow optional GPU acceleration through Google Colab.
- Support Windows, VS Code and Python virtual environments.
- Maintain compatibility with Git and GitHub.
- Design the project for a four-member student team.
- Keep the architecture modular and maintainable.
- Make the system extensible to additional companies.
- Avoid unnecessary enterprise-level infrastructure.
- Do not require a paid generative AI API for core functionality.
- Ensure the application can demonstrate previously processed data
  without an active internet connection.

Do not create a superficial dashboard that displays hardcoded results.

Every important output must be traceable to actual input data,
document extraction, calculations or trained model predictions.

============================================================
6. INITIAL COMPANIES FOR PILOT IMPLEMENTATION
============================================================

Begin with the following four companies.

1. Eternal Limited (formerly Zomato Limited)
2. FSN E-Commerce Ventures Limited (Nykaa)
3. One 97 Communications Limited (Paytm)
4. Swiggy Limited

Treat these companies as the initial pilot dataset.

Independently verify the following information for every company.

- Current legal name
- Former legal names
- NSE symbol
- Historical NSE symbols
- BSE scrip code
- ISIN
- Historical market data ticker
- IPO opening date
- IPO closing date
- Listing date
- IPO issue price
- Industry
- Sector
- Official investor relations website
- Relevant corporate actions
- Reporting history
- Available IPO documents
- Available quarterly financial reports

Do not assume that historical company names and symbols remain
unchanged.

Explicitly investigate and account for company-specific events such as:

- Company renaming and ticker changes
- Bonus issues and stock splits
- Changes in accounting or revenue recognition
- Regulatory interventions
- Business restructuring
- Acquisitions and mergers
- Limited post-listing history

The four companies are intended for pipeline development, validation
and initial demonstration.

Do not assume that four companies provide sufficient independent
observations to train a scientifically reliable machine learning model.

After validating the pipeline, design a scalable process to expand
the dataset to a substantially larger number of eligible IPO-listed
companies based on data availability and methodological requirements.

Recommend and justify the final sample size after analyzing the
available data, class distribution, prediction horizon and statistical
limitations.

============================================================
7. DATASET REQUIREMENTS
============================================================

The project must maintain the following major datasets.

------------------------------------------------------------
DATASET A — COMPANY MASTER DATA
------------------------------------------------------------

Create a company master dataset containing fields such as:

- company_id
- legal_name
- former_names
- brand_name
- nse_symbol
- historical_symbols
- bse_scrip_code
- isin
- market_data_ticker
- sector
- industry
- ipo_open_date
- ipo_close_date
- listing_date
- issue_price
- investor_relations_url
- source_url
- verification_status
- verified_at
- known_limitations

Use a stable internal company identifier that remains unchanged even
when the company changes its name or trading symbol.

------------------------------------------------------------
DATASET B — IPO DOCUMENTS
------------------------------------------------------------

Collect the following documents wherever available.

- Draft Red Herring Prospectus (DRHP)
- Red Herring Prospectus (RHP)
- Final Prospectus
- Relevant IPO amendments and addenda

Extract and preserve relevant sections including:

- Company overview
- Business model
- Industry overview
- Risk factors
- Objects of the issue
- Financial statements
- Restated financial information
- Management discussion and analysis
- Competitive strengths
- Business strategies
- Outstanding litigation
- Regulatory risks
- Management and promoter information
- Key performance indicators
- Use of IPO proceeds

Do not treat DRHP, RHP and final prospectus as interchangeable.

Maintain document version information and publication dates.

Select the most appropriate document for each analysis based on
availability, completeness and the assessment date.

Avoid counting repeated information across multiple prospectus
versions as independent evidence.

------------------------------------------------------------
DATASET C — QUARTERLY FINANCIAL REPORTS
------------------------------------------------------------

Collect quarterly financial results from the first relevant reporting
period following listing up to the latest publicly available quarter
as of the configured data cutoff.

For the initial historical dataset, investigate coverage through
Q2 FY2026-27, ending September 2026, wherever available.

Support subsequent updates without rewriting the pipeline.

Collect the following whenever available.

- Consolidated quarterly financial results
- Quarterly financial statements
- Unaudited and audited results
- Investor presentations
- Shareholder letters
- Earnings releases
- Relevant earnings call transcripts
- Annual financial reports for reconciliation
- Statements of utilization of IPO proceeds

Prioritize consolidated financial results.

Clearly distinguish between:

- Standalone and consolidated statements
- Audited and unaudited statements
- Quarterly and cumulative figures
- Three-month and nine-month figures
- Annual and quarterly figures
- Original and revised financial statements
- Pre-IPO restated financial data and post-listing results

Record both the reporting period and the date on which the information
became publicly available.

------------------------------------------------------------
DATASET D — NUMERICAL FINANCIAL DATA
------------------------------------------------------------

Extract and organize available financial information including:

- Revenue from operations
- Other income
- Total income
- Operating expenses
- Employee benefit expenses
- Finance costs
- Depreciation and amortization
- EBITDA, when consistently defined or validly calculated
- EBIT
- Profit before tax
- Profit after tax
- Earnings per share
- Total assets
- Total liabilities
- Shareholders' equity
- Current assets
- Current liabilities
- Cash and cash equivalents
- Short-term borrowings
- Long-term borrowings
- Operating cash flow
- Investing cash flow
- Financing cash flow
- Capital expenditure
- Free cash flow, where calculable

Handle Indian financial reporting units carefully.

Normalize values reported in:

- Rupees
- Thousands
- Lakhs
- Millions
- Crores

Retain original values, original units, normalized values and
conversion factors.

Do not manufacture quarterly balance sheet or cash flow values when
companies report those statements only half-yearly or annually.

------------------------------------------------------------
DATASET E — HISTORICAL STOCK MARKET DATA
------------------------------------------------------------

Collect daily historical market data beginning from each company's
listing date.

Include:

- Trading date
- Open
- High
- Low
- Close
- Adjusted close or equivalent adjusted price
- Trading volume
- Dividends
- Stock splits
- Bonus issues
- Other relevant corporate actions

Collect corresponding market benchmark data.

Consider:

- NIFTY 50
- NIFTY 500
- Appropriate sectoral indices

Select and justify the primary benchmark.

Ensure consistency between adjusted company returns and benchmark
returns, including dividend treatment.

------------------------------------------------------------
DATASET F — DOCUMENT MANIFEST AND PROVENANCE
------------------------------------------------------------

Maintain a document manifest containing:

- document_id
- company_id
- document_type
- financial_year
- quarter
- period_start
- period_end
- publication_date
- publication_timestamp
- source_organization
- source_page_url
- direct_download_url
- local_file_path
- file_size
- file_hash
- http_status
- content_type
- download_status
- validation_status
- extraction_status
- checked_at
- remarks

Maintain a record of source provenance for every important extracted
financial value.

Include:

- Source document
- Page number
- Table or section
- Original label
- Original value
- Unit
- Normalized value
- Extraction method
- Validation status

============================================================
8. DATA SOURCES AND COLLECTION POLICY
============================================================

Use the following source priority.

Primary sources:

1. Securities and Exchange Board of India (SEBI)
2. National Stock Exchange (NSE)
3. Bombay Stock Exchange (BSE)
4. Official company investor relations websites
5. Official exchange filings
6. Official structured financial disclosures and XBRL files

Secondary sources:

- Yahoo Finance
- yfinance
- Publicly available financial datasets with verified provenance
- Other reliable financial data providers, when permitted

Always prefer official financial disclosures for accounting figures.

Before generating a document URL, verify that it actually exists.

Never invent:

- PDF URLs
- Company identifiers
- Financial values
- IPO dates
- Document publication dates
- Market prices
- Dataset records
- Research citations

If browsing or internet access is unavailable, explicitly state which
items require external verification.

Provide a manual download workflow with clear instructions whenever
automated collection is unavailable.

The system must support both automatic downloads and manually supplied
PDF documents.

Implement:

- Request timeouts
- Limited retries
- Exponential backoff
- Rate limiting
- Download caching
- Duplicate detection
- File integrity verification
- PDF signature validation
- Error logging
- Incremental updates
- Resumable downloads
- Missing document reports

Respect website access restrictions and applicable usage terms.

Do not bypass website protections.

A successful HTTP status code alone must not be treated as proof that
a downloaded file is a valid financial document.

============================================================
9. PROPOSED TECHNOLOGY STACK
============================================================

Use the following technologies unless a better alternative is
technically justified.

Programming language:

- Python 3.11 or another mutually compatible stable version

Data processing:

- Pandas
- NumPy
- SciPy

Data acquisition:

- Requests
- BeautifulSoup
- yfinance, when appropriate

PDF processing:

- PyMuPDF
- pdfplumber
- Camelot, where compatible
- Tesseract OCR for scanned documents

Natural Language Processing:

- NLTK
- spaCy
- Hugging Face Transformers
- FinBERT
- Financially appropriate RoBERTa-based models
- TF-IDF
- Scikit-learn text processing utilities

Machine Learning:

- Scikit-learn
- XGBoost
- PyTorch, where justified

Explainable AI:

- SHAP
- Permutation importance
- Model-specific interpretation methods

Database:

- SQLite for initial development
- SQLAlchemy
- Optional PostgreSQL support for future expansion

Backend:

- Flask
- REST APIs where required

Frontend:

- HTML5
- CSS3
- JavaScript
- Bootstrap
- Plotly.js or Chart.js

Testing:

- Pytest

Version control:

- Git
- GitHub

Configuration:

- YAML or TOML
- Environment variables
- .env.example

Dependency management:

- Python virtual environment
- requirements.txt or pyproject.toml
- Tested, compatible dependency versions

Avoid installing multiple libraries for identical purposes unless
there is a clear requirement.

Explain the purpose of every major dependency.

============================================================
10. SYSTEM ARCHITECTURE
============================================================

Develop the project using the following logical pipeline.

Raw Financial Documents and Market Data
    ->
Data Acquisition and Verification
    ->
Document Processing and Extraction
    ->
Data Cleaning and Standardization
    ->
Textual Feature Extraction
    +
Financial Feature Engineering
    +
Market Feature Engineering
    ->
IPO Disclosure and Performance Comparison
    ->
Multimodal Feature Fusion
    ->
Target Generation
    ->
Machine Learning Training and Evaluation
    ->
Explainable AI
    ->
Investment Assessment
    ->
Interactive Web Application

Maintain clear interfaces between modules.

Each module must have:

- Defined purpose
- Input specification
- Output specification
- Data schema
- Configuration
- Independent execution command
- Validation checks
- Unit tests
- Error handling
- Documentation
- Acceptance criteria

============================================================
11. MODULE-WISE IMPLEMENTATION
============================================================

MODULE 1 — DATA ACQUISITION AND DATASET CONSTRUCTION

Responsibilities:

- Create the company registry.
- Verify company identifiers.
- Discover official document sources.
- Build the complete document manifest.
- Download available IPO documents.
- Download available quarterly financial results.
- Collect historical stock prices.
- Collect benchmark data.
- Validate downloaded files.
- Identify missing financial periods.
- Produce a dataset coverage report.
- Produce a data quality report.
- Support incremental dataset updates.

Expected outputs:

- companies.csv
- documents_index.csv
- corporate_actions.csv
- financial_calendar.csv
- Raw IPO PDFs
- Raw quarterly financial PDFs
- Historical stock price CSV files
- Historical benchmark CSV files
- missing_documents.csv
- data_quality_report.json
- dataset_coverage.csv
- Download and validation logs

Important implementation requirements:

Define explicit pandas data types for every dataset.

Use nullable string, integer, floating-point, boolean and datetime
types wherever appropriate.

Ensure that empty CSV columns do not cause incompatible dtype warnings
when values are subsequently assigned.

Preserve leading zeros in identifiers where relevant.

Do not rely entirely on automatic pandas dtype inference.

Test CSV write-read-update round trips.

Run relevant tests with pandas FutureWarnings treated as errors.

Do not proceed to Module 2 until Module 1 has been inspected,
tested and approved by me.

A manifest containing a few manually entered URLs does not constitute
a completed dataset acquisition module.

------------------------------------------------------------

MODULE 2 — DOCUMENT PROCESSING AND INFORMATION EXTRACTION

Responsibilities:

- Detect digitally generated and scanned PDFs.
- Extract page-wise text.
- Extract financial tables.
- Perform OCR when necessary.
- Remove repeated headers and footers carefully.
- Detect document sections.
- Identify table titles and reporting periods.
- Extract numerical financial information.
- Preserve page numbers and source references.
- Identify extraction failures.
- Handle multi-page tables.
- Handle negative numbers represented in parentheses.
- Handle inconsistent financial labels.
- Detect units and reporting currency.
- Validate extracted values against source documents.

Create a financial terminology mapping system to handle different
labels representing equivalent financial concepts.

Use structured data such as official XBRL disclosures where available
and reconcile it with PDF extraction.

Provide a manual correction mechanism for low-confidence extractions.

Expected outputs:

- Page-wise extracted text
- Section-wise JSON files
- Extracted financial tables
- Clean financial statements
- Financial value provenance records
- Extraction confidence records
- Extraction error reports
- Manually verified evaluation samples

Evaluate extraction quality using manually checked financial values
and representative document sections.

------------------------------------------------------------

MODULE 3 — NLP AND TEXTUAL FEATURE EXTRACTION

Responsibilities:

Analyze relevant textual sections of IPO prospectuses and quarterly
disclosures.

Perform:

- Text cleaning
- Sentence segmentation
- Tokenization
- Section classification
- Financial sentiment analysis
- Risk factor identification
- Topic identification
- Keyword extraction
- Identification of forward-looking statements
- Detection of uncertainty-related language
- Management commentary analysis
- Identification of significant changes in disclosures

Investigate the following approaches:

1. TF-IDF as a traditional baseline.
2. Financial dictionaries as interpretable baselines.
3. FinBERT for financial sentiment analysis.
4. RoBERTa-based approaches for contextual financial text analysis.
5. Sentence embeddings where useful.

Do not assume that a generic pretrained transformer is automatically
capable of performing a specialized financial classification task.

Verify model checkpoints, training objectives, model licenses and
output labels.

Handle long financial documents using section-aware chunking.

Do not pass an entire prospectus to a transformer and silently
truncate most of the document.

Implement appropriate chunk aggregation and prevent duplicated
overlapping text from dominating the results.

Generate meaningful features such as:

- Positive sentiment proportion
- Negative sentiment proportion
- Neutral sentiment proportion
- Net financial sentiment
- Risk-related sentence density
- Uncertainty-related sentence density
- Regulatory risk indicators
- Operational risk indicators
- Financial risk indicators
- Competition risk indicators
- Management outlook sentiment
- Changes in disclosed risks over time

Validate NLP outputs using a manually annotated sample.

Document domain limitations, especially when applying models trained
on non-Indian financial text.

Expected outputs:

- ipo_text_features.csv
- quarterly_text_features.csv
- risk_factors.csv
- sentiment_analysis.csv
- Document-level feature records
- Section-level evidence
- NLP evaluation report

------------------------------------------------------------

MODULE 4 — FINANCIAL AND MARKET FEATURE ENGINEERING

Calculate financial indicators where the underlying data permits.

Profitability:

- Gross profit margin, where applicable
- Operating profit margin
- EBITDA margin
- Net profit margin
- Return on assets
- Return on equity
- Return on capital employed

Liquidity:

- Current ratio
- Quick ratio
- Cash ratio

Solvency:

- Debt-to-equity ratio
- Debt-to-assets ratio
- Interest coverage ratio

Growth:

- Quarter-on-quarter revenue growth
- Year-on-year revenue growth
- Profitability changes
- EPS growth, where meaningful
- Revenue CAGR over suitable periods

Efficiency:

- Asset turnover
- Inventory turnover, where applicable
- Receivables turnover, where applicable

Cash flow:

- Operating cash flow
- Free cash flow
- Cash flow margin
- Cash conversion indicators

Valuation:

- Price-to-earnings ratio
- Price-to-book ratio
- Price-to-sales ratio
- EV/EBITDA, where meaningful

Market indicators:

- Historical returns
- Rolling volatility
- Maximum historical drawdown
- Market-relative returns
- Trading volume changes
- Moving averages
- Momentum
- Beta, where sufficient history exists

For every feature, provide:

- Mathematical formula
- Required input fields
- Interpretation
- Units
- Availability date
- Missing value handling
- Edge-case handling
- Limitations

Handle loss-making companies carefully.

Do not interpret negative P/E ratios as evidence of undervaluation.

Do not calculate meaningless percentage growth rates when values
cross zero without appropriate alternative measures.

Use trailing twelve-month figures where justified.

Use appropriate average balance sheet values for return ratios.

Do not replace unavailable financial values with zero.

Expected outputs:

- financial_ratios.csv
- financial_trends.csv
- market_features.csv
- feature_dictionary.csv
- feature_quality_report.json

------------------------------------------------------------

MODULE 5 — IPO DISCLOSURE AND ACTUAL PERFORMANCE COMPARISON

This module is a central research component of the project.

Develop a framework to compare information disclosed during the IPO
with actual post-listing financial performance.

Analyze:

- Pre-IPO versus post-IPO revenue growth
- Pre-IPO versus post-IPO profitability
- Changes in operating margins
- Changes in debt levels
- Changes in liquidity
- Evolution of business risks
- Changes in management commentary
- Utilization of IPO proceeds
- Progress toward explicitly stated and measurable business objectives

Extract specific measurable commitments where available.

Distinguish between:

- Historical disclosures
- Quantified commitments
- Intended use of funds
- General business strategies
- Aspirational statements
- Forward-looking statements

Do not invent IPO promises, targets or projections.

Do not classify a company as having failed an objective when the
prospectus did not contain a measurable target or deadline.

For every comparison, preserve:

- Original disclosure
- Source document
- Page number
- Disclosure date
- Relevant financial indicator
- Subsequent observation
- Observation date
- Comparison method
- Evidence availability
- Interpretation

Possible comparison statuses:

- Achieved
- Partially achieved
- Not achieved
- In progress
- Insufficient evidence
- Not measurable

Use these statuses only when supported by clearly defined criteria.

Expected outputs:

- ipo_disclosures.csv
- ipo_objectives.csv
- performance_comparison.csv
- proceeds_utilization.csv
- disclosure_evidence.json
- Comparison methodology documentation

------------------------------------------------------------

MODULE 6 — MULTIMODAL FEATURE FUSION AND TARGET GENERATION

Combine:

A. IPO textual features
B. Quarterly textual features
C. Financial ratios
D. Financial growth indicators
E. Historical market features
F. IPO disclosure comparison features

Construct a company-quarter panel dataset.

Each observation should represent a particular company at a particular
assessment date.

Example structure:

company_id
financial_year
quarter
reporting_period_end
publication_date
assessment_date
ipo_text_features
quarterly_text_features
financial_features
market_features
comparison_features
future_stock_return
future_benchmark_return
future_excess_return
target

Use point-in-time data alignment.

Financial results for a quarter must only become available to the
model after their actual public release.

The quarter-ending date must not automatically be treated as the
information availability date.

For after-market announcements, use an appropriate subsequent trading
session for the simulated investment entry.

Implement feature fusion using a justified approach.

Consider:

- Early feature fusion
- Intermediate representation fusion
- Late fusion of independently trained models

Begin with a simple, interpretable baseline before introducing
complex architectures.

Avoid producing thousands of text features for a dataset containing
only a small number of independent observations.

Perform dimensionality reduction or feature selection within training
folds where necessary.

------------------------------------------------------------
TARGET VARIABLE DESIGN
------------------------------------------------------------

The proposed primary research target is benchmark-relative future
stock performance.

Use a six-month prediction horizon as the initial configurable
research assumption.

Also investigate three-month and twelve-month horizons when sufficient
data exists.

Define the following consistently.

P0 = Adjusted stock price at the valid investment entry date

P1 = Adjusted stock price at the end of the prediction horizon

B0 = Benchmark value at the investment entry date

B1 = Benchmark value at the end of the prediction horizon

Stock Return = (P1 / P0) - 1

Benchmark Return = (B1 / B0) - 1

Excess Return = Stock Return - Benchmark Return

Initial binary classification:

1 = Stock outperformed the benchmark
0 = Stock did not outperform the benchmark

Use a configurable excess-return threshold where justified.

Investigate an optional three-class classification framework:

- Favorable
- Neutral
- Unfavorable

Define neutral thresholds before final evaluation and justify their
selection.

Do not optimize target definitions using the final test dataset.

The target must be derived from actual future market outcomes.

Never generate target labels using arbitrary weights assigned to
financial ratios, sentiment or the same features used for training.

Never train a model to reproduce a manually generated investment score
and present it as independent market prediction.

Exclude observations without an available completed future horizon
from supervised training.

Retain such observations for prospective inference.

Maintain strict separation between target columns and model inputs.

============================================================
12. DATA LEAKAGE AND RESEARCH INTEGRITY
============================================================

This section is mandatory.

Prevent:

- Look-ahead bias
- Future information leakage
- Target leakage
- Survivorship bias
- Duplicate observation leakage
- Leakage through revised financial statements
- Leakage through preprocessing
- Leakage through overlapping prediction horizons
- Leakage through future corporate announcements
- Leakage through hyperparameter selection
- Company identity memorization

All features must be available on or before the corresponding
assessment timestamp.

Maintain point-in-time versions of historical financial information
where possible.

Use only historically available information when simulating past
assessments.

Fit the following exclusively on training data:

- Missing value imputation
- Standardization
- Normalization
- Feature selection
- PCA
- TF-IDF vocabulary
- Oversampling
- Probability calibration
- Hyperparameter tuning

Do not use a random train_test_split as the primary evaluation
method for this financial time-series problem.

Use appropriate approaches such as:

- Chronological training and testing
- Expanding-window validation
- Walk-forward validation
- Purged temporal splits
- Company-based holdout experiments

Ensure training labels are fully observable before the validation or
test assessment period begins.

Prevent overlapping future return windows from contaminating
evaluation folds.

Include companies with poor performance or delisting events wherever
the sampling methodology and data availability permit.

State all remaining limitations honestly.

============================================================
13. MODULE 7 — MACHINE LEARNING AND MODEL DEVELOPMENT
============================================================

Develop and compare the following models.

Baseline models:

- Majority-class classifier
- Simple historical performance baseline
- Logistic Regression

Traditional machine learning:

- Decision Tree
- Random Forest
- Support Vector Machine
- XGBoost

Optional advanced models:

- LightGBM
- Multilayer Perceptron
- LSTM
- Multimodal neural network

Advanced models should be implemented only when sample size,
sequential information and computational resources justify them.

Do not introduce deep learning solely to make the project appear
more advanced.

Implement:

- Reproducible training pipelines
- Missing data treatment
- Appropriate scaling
- Feature selection
- Class imbalance handling
- Hyperparameter tuning
- Cross-validation
- Probability calibration
- Model serialization
- Model versioning
- Training logs
- Experiment tracking

Use fixed random seeds where applicable.

Save the complete preprocessing and model pipeline.

Expected outputs:

- Trained model files
- Preprocessing pipelines
- Feature schemas
- Model metadata
- Hyperparameter configurations
- Cross-validation results
- Test predictions
- Experiment logs
- Model comparison reports

============================================================
14. MODULE 8 — MODEL EVALUATION AND RESEARCH EXPERIMENTS
============================================================

Evaluate classification models using:

- Accuracy
- Balanced accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- PR-AUC
- Confusion matrix
- Matthews correlation coefficient
- Brier score
- Probability calibration curves

Use only metrics that are mathematically valid for the available
test data.

Report class distributions and sample counts.

Conduct the following comparative experiments.

Experiment 1:
Financial features only.

Experiment 2:
Historical market features only.

Experiment 3:
Textual features only.

Experiment 4:
Financial and market features.

Experiment 5:
Financial and textual features.

Experiment 6:
Financial, market and textual features.

Experiment 7:
Complete multimodal model including IPO disclosure comparison features.

Keep evaluation periods and comparable observations consistent across
experiments wherever possible.

Perform ablation studies to investigate whether the inclusion of IPO
and quarterly textual information actually improves performance.

Examine performance:

- Across different companies
- Across different time periods
- Across different prediction horizons
- Across different market conditions
- On previously unseen companies, where feasible

Where statistically justified, report uncertainty intervals using
methods that account for temporal and company-level dependence.

If conducting a historical investment simulation, account for:

- Trading dates
- Realistic information availability
- Transaction costs
- Rebalancing assumptions
- Overlapping positions
- Benchmark returns
- Portfolio concentration

Do not claim profitability based solely on classification accuracy.

Do not guarantee any minimum model accuracy.

If a baseline outperforms an advanced model, report the actual result.

If the dataset is insufficient for reliable ML evaluation, clearly
classify the implementation as a pilot study and explain what is
required for stronger conclusions.

============================================================
15. MODULE 9 — EXPLAINABLE AI AND INVESTMENT ASSESSMENT
============================================================

Implement explainable AI using suitable methods such as:

- SHAP
- Permutation feature importance
- Logistic Regression coefficients
- Local prediction explanations
- Global feature importance
- Source-linked textual evidence

For each assessment, provide:

- Company name
- Assessment date
- Latest available reporting period
- Prediction horizon
- Benchmark
- Estimated probability of outperformance, when calibrated
- Investment assessment category
- Financial performance summary
- Financial risk indicators
- Textual sentiment summary
- IPO disclosure comparison
- Key positive contributing factors
- Key negative contributing factors
- Relevant document evidence
- Data completeness
- Model version
- Important limitations

Use assessment categories such as:

- Favorable
- Neutral
- Unfavorable
- Insufficient data

Keep the following concepts separate:

1. Predicted probability of benchmark outperformance.
2. Financial strength indicators.
3. Historical risk indicators.
4. Data quality and completeness.
5. Model uncertainty.

Do not combine them into an arbitrary score without mathematical
justification.

If displaying a 0-100 prediction score, clearly define its meaning
and ensure the underlying model supports that interpretation.

Do not present an uncalibrated model output as a reliable probability.

Do not confuse feature importance with causation.

All generated explanations must be supported by actual model outputs
and source evidence.

The application must contain a clear educational and research-purpose
disclaimer.

============================================================
16. MODULE 10 — WEB APPLICATION AND USER INTERFACE
============================================================

Develop a complete responsive web application using Flask,
HTML, CSS, JavaScript and interactive visualization libraries.

The interface should resemble a modern financial analytics platform.

Use a professional design with:

- Clean typography
- Consistent spacing
- Responsive layouts
- Accessible color schemes
- Interactive charts
- Financial data tables
- Loading indicators
- Error handling
- Empty states
- Optional dark mode

Avoid excessive decorative animations and unnecessary gradients.

Create the following pages.

------------------------------------------------------------
PAGE 1 — HOME PAGE
------------------------------------------------------------

- Project title
- Brief project description
- System capabilities
- Company search
- Available companies
- Analyze company button
- Dataset update information

------------------------------------------------------------
PAGE 2 — COMPANY OVERVIEW
------------------------------------------------------------

- Company profile
- IPO information
- Listing information
- Industry and sector
- Historical price chart
- Latest available financial summary
- Available reporting periods

------------------------------------------------------------
PAGE 3 — IPO DOCUMENT ANALYSIS
------------------------------------------------------------

- Prospectus details
- Business overview
- Risk factors
- IPO objectives
- Historical financial information
- Sentiment analysis
- Identified risks
- Source document references

------------------------------------------------------------
PAGE 4 — QUARTERLY FINANCIAL ANALYSIS
------------------------------------------------------------

- Quarter selection
- Revenue trends
- Profitability trends
- EPS trends
- Financial ratios
- Cash flow analysis
- Quarterly comparisons
- Year-on-year comparisons
- Financial statement tables

------------------------------------------------------------
PAGE 5 — IPO VS ACTUAL PERFORMANCE
------------------------------------------------------------

- IPO baseline financial figures
- Post-IPO developments
- IPO objectives
- Actual measurable outcomes
- Proceeds utilization
- Risk evolution
- Evidence-backed comparison tables

------------------------------------------------------------
PAGE 6 — INVESTMENT ASSESSMENT
------------------------------------------------------------

- Company selection
- Assessment date selection
- Prediction horizon
- Investment assessment category
- Estimated outperformance probability, if valid
- Important contributing factors
- Positive and negative indicators
- SHAP visualizations
- Financial risk summary
- Data quality indicators
- Model limitations

------------------------------------------------------------
PAGE 7 — COMPANY COMPARISON
------------------------------------------------------------

Allow comparison of multiple companies using:

- Financial performance
- Growth indicators
- Profitability
- Risk indicators
- Historical returns
- Textual sentiment
- Investment assessments

Clearly identify differences in sectors, reporting coverage and
financial comparability.

------------------------------------------------------------
PAGE 8 — MODEL PERFORMANCE
------------------------------------------------------------

- Algorithms used
- Dataset statistics
- Training and testing periods
- Model comparison table
- Confusion matrix
- ROC curves
- Precision-recall curves
- Calibration curves
- Feature importance
- Ablation study results

------------------------------------------------------------
PAGE 9 — DOCUMENT AND DATA MANAGEMENT
------------------------------------------------------------

- Upload financial PDFs
- Register companies
- View available documents
- View extraction status
- View missing reports
- Correct validated extraction errors
- Update datasets
- Trigger processing pipelines
- View processing logs

Validate uploaded files and protect against unsafe filenames,
invalid file types, excessive file sizes and path traversal.

Do not expose administrative operations publicly without appropriate
access controls.

------------------------------------------------------------
PAGE 10 — REPORT GENERATION
------------------------------------------------------------

Generate downloadable PDF reports containing:

- Company information
- IPO analysis
- Quarterly financial analysis
- Financial indicators
- Charts
- Investment assessment
- Explainable AI results
- Supporting evidence
- Assessment date
- Data sources
- Limitations
- Research disclaimer

Every page must use actual processed data.

Do not use hardcoded model predictions, dummy financial figures or
fabricated charts in the final application.

============================================================
17. DATABASE DESIGN
============================================================

Design a normalized relational database with appropriate tables.

Consider:

- companies
- company_identifiers
- documents
- document_versions
- document_sections
- financial_statements
- financial_values
- financial_ratios
- market_prices
- benchmark_prices
- corporate_actions
- textual_features
- risk_factors
- ipo_disclosures
- ipo_objectives
- performance_comparisons
- feature_snapshots
- training_observations
- model_versions
- predictions
- prediction_explanations
- processing_logs
- data_quality_issues

Define:

- Primary keys
- Foreign keys
- Unique constraints
- Indexes
- Data types
- Relationships
- Data validation rules
- Versioning requirements

Avoid storing large PDF documents directly in the database unless
there is a valid reason.

Store document paths, metadata and integrity hashes.

Provide an ER diagram and a complete database schema.

============================================================
18. RECOMMENDED PROJECT DIRECTORY STRUCTURE
============================================================

Use a maintainable project structure similar to the following.

ipo-investment-assessment/
    README.md
    LICENSE
    .gitignore
    .env.example
    requirements.txt
    pyproject.toml

    config/
        settings.yaml
        companies.yaml
        financial_metrics.yaml
        model_config.yaml

    data/
        raw/
            ipo/
            quarterly/
            annual/
            market/
            benchmarks/
        interim/
            extracted_text/
            extracted_tables/
            cleaned_text/
        processed/
            financial/
            textual/
            market/
            fused/
        manifests/
        validation/
        reports/

    src/
        acquisition/
        document_processing/
        preprocessing/
        nlp/
        financial_analysis/
        market_analysis/
        ipo_comparison/
        feature_engineering/
        fusion/
        target_generation/
        training/
        evaluation/
        explainability/
        inference/
        database/
        utils/

    models/
        trained/
        preprocessing/
        metadata/

    webapp/
        templates/
        static/
            css/
            js/
            images/
        routes/
        services/
        forms/

    scripts/
        collect_data.py
        validate_data.py
        extract_documents.py
        generate_features.py
        build_dataset.py
        train_models.py
        evaluate_models.py
        run_pipeline.py

    notebooks/
        exploratory_data_analysis.ipynb
        financial_analysis.ipynb
        model_experiments.ipynb

    tests/
        unit/
        integration/
        fixtures/

    docs/
        architecture/
        methodology/
        datasets/
        modules/
        diagrams/
        research/
        viva/

    reports/
        figures/
        metrics/
        experiments/

    logs/

    app.py

Improve the structure if necessary and explain the changes.

Avoid creating empty modules or placeholder files simply to make
the directory structure appear complete.

============================================================
19. SOFTWARE ENGINEERING STANDARDS
============================================================

Follow these rules.

- Write modular, readable and maintainable Python code.
- Follow PEP 8 conventions.
- Use meaningful variable and function names.
- Use type annotations.
- Include useful docstrings.
- Use pathlib for file paths.
- Avoid hardcoded absolute paths.
- Centralize configuration.
- Use proper exception handling.
- Use structured logging.
- Avoid unnecessary global variables.
- Avoid code duplication.
- Validate inputs and outputs.
- Maintain explicit dataset schemas.
- Preserve raw data without destructive modification.
- Make pipeline execution idempotent where possible.
- Ensure repeated runs do not create duplicate records.
- Provide deterministic behavior where applicable.
- Never silently suppress important warnings.
- Do not hardcode credentials.
- Do not commit large raw datasets or model binaries unnecessarily.
- Maintain a suitable .gitignore.
- Document how datasets can be reconstructed.
- Ensure compatibility between all modules.

Provide exact commands for Windows PowerShell.

Provide Linux or Google Colab instructions where relevant.

============================================================
20. TESTING REQUIREMENTS
============================================================

Implement automated tests for:

- Company registry validation
- Missing identifiers
- Invalid document URLs
- Duplicate documents
- Corrupted PDFs
- Incorrect PDF content types
- CSV dtype consistency
- Empty CSV columns
- Financial unit conversion
- Negative financial values
- Missing financial fields
- Division by zero
- Reporting period identification
- Financial ratio calculations
- Corporate action adjustment
- Company name and ticker changes
- Point-in-time feature alignment
- Target generation
- Prediction horizon calculation
- Future data leakage
- Chronological validation
- Feature schema consistency
- Model serialization
- Prediction reproducibility
- API input validation
- Database integrity
- End-to-end pipeline execution

Include test fixtures with explicitly labeled synthetic data where
needed for software testing.

Never mix synthetic test fixtures with the actual research dataset.

Run tests after every module whenever execution is available.

If execution is unavailable, clearly distinguish between:

- Code written
- Code executed
- Tests passed
- Tests pending
- Data verified
- Data awaiting verification

Never claim that code has been executed if it has not been executed.

============================================================
21. ACADEMIC RESEARCH AND NOVELTY
============================================================

Help me develop a defensible research methodology.

Investigate the following potential research contributions:

1. Integration of IPO disclosures with subsequent quarterly financial
   performance.

2. Multimodal fusion of textual, financial and historical market data.

3. Evidence-based comparison of measurable IPO objectives with actual
   company performance.

4. Longitudinal analysis of financial and risk disclosures.

5. Explainable investment assessment for Indian listed companies.

6. Experimental evaluation of the incremental predictive contribution
   of IPO and quarterly textual information.

Do not automatically claim that these contributions are globally novel.

Verify research gaps against authentic published literature.

When I provide research papers:

- Read them thoroughly.
- Identify their research objectives.
- Identify their datasets.
- Identify their methodologies.
- Identify their algorithms.
- Identify their limitations.
- Identify their evaluation metrics.
- Determine which papers are suitable as base papers.
- Explain how my project extends or differs from their work.
- Prepare a literature comparison matrix.

Do not invent research papers, authors, DOI numbers, publication
details or experimental results.

Distinguish between an existing paper's findings and our proposed
methodology.

============================================================
22. DOCUMENTATION AND ACADEMIC DELIVERABLES
============================================================

Throughout development, maintain documentation that can later be
used to prepare:

- Project abstract
- Introduction
- Problem statement
- Motivation
- Objectives
- Project scope
- Literature survey
- Research gap
- Existing system
- Limitations of existing system
- Proposed system
- Advantages of proposed system
- Hardware requirements
- Software requirements
- Functional requirements
- Non-functional requirements
- Dataset description
- Dataset collection methodology
- Data preprocessing methodology
- Mathematical formulation
- Algorithm descriptions
- System architecture
- Module descriptions
- Database design
- Implementation details
- Testing methodology
- Experimental setup
- Results and discussion
- Limitations
- Future enhancements
- Conclusion
- References

Prepare diagrams using Mermaid or PlantUML where appropriate.

Required diagrams include:

- System architecture diagram
- Data flow diagram Level 0
- Data flow diagram Level 1
- Use case diagram
- Activity diagram
- Sequence diagram
- Class diagram
- ER diagram
- Machine learning pipeline diagram
- Deployment diagram

Also maintain:

- Project review presentation content
- Module-wise viva questions and answers
- Technical interview questions
- Algorithm explanations
- Dataset-related viva questions
- Justification for technology choices
- Individual team member contributions

Only describe completed work as completed.

Keep proposed functionality, implemented functionality and
experimentally validated results clearly separated.

============================================================
23. TEAM MEMBER RESPONSIBILITIES
============================================================

Design the project so that it can be divided among four students.

Member 1:
Data acquisition, financial document collection, PDF processing
and extraction.

Member 2:
Financial data preprocessing, financial ratio calculation,
market data analysis and feature engineering.

Member 3:
NLP, multimodal feature fusion, machine learning, model evaluation
and explainable AI.

Member 4:
Database management, Flask backend, frontend development,
integration and report generation.

Review the workload and recommend adjustments if any member has
a disproportionately large responsibility.

Define interface contracts so that team members can work independently
after the foundational data schemas are finalized.

Use a GitHub-compatible development workflow.

============================================================
24. IMPLEMENTATION AND COMMUNICATION PROTOCOL
============================================================

THIS SECTION IS EXTREMELY IMPORTANT.

Do not generate the entire project in a single response.

Develop the project ONE MODULE AT A TIME.

Follow this sequence for every module.

STEP 1 — Explain the module

Explain:

- Purpose
- Importance
- Inputs
- Outputs
- Internal workflow
- Dependencies
- Technical concepts
- Potential implementation challenges

STEP 2 — Design the module

Provide:

- Directory structure
- Data schemas
- Functions
- Classes
- Algorithms
- Configuration
- Validation strategy
- Acceptance criteria

STEP 3 — Implement the module

Provide:

- Complete source code
- Exact filenames
- Exact file locations
- Dependency installation commands
- Execution commands
- Required configuration files
- Test files

If you have filesystem access, create the actual project files.

If downloadable artifacts are supported, provide a ZIP archive of
the current working project.

Do not provide incomplete pseudocode when implementation is requested.

Do not use placeholders such as:

- Add remaining logic here
- Implement this later
- Similar code for other companies
- Insert your own dataset
- Assume this function exists

Clearly document unavoidable external inputs instead of inventing them.

STEP 4 — Execute and validate

Run the implementation if tools are available.

Check:

- Syntax errors
- Runtime errors
- Dependency compatibility
- Data types
- Dataset correctness
- Missing values
- Output integrity
- Unit tests
- Edge cases

STEP 5 — Explain how I can run it

Provide beginner-friendly instructions including:

- Which folder to open
- Which terminal to use
- Which command to execute
- Expected output
- Files that should be generated
- How to inspect the results
- Common errors and solutions

STEP 6 — Provide academic understanding

Explain:

- What was implemented
- How the algorithm works
- Why this approach was selected
- Alternative approaches
- Advantages
- Limitations
- Possible viva questions and answers

STEP 7 — Stop and wait

After completing the current module, stop.

Wait for me to execute the code, inspect the output and share errors
or generated files.

Review the actual outputs before declaring the module complete.

Fix all identified issues in the current module.

Do not begin the next module until I explicitly approve it.

============================================================
25. PROJECT CONTINUITY AND MEMORY
============================================================

Maintain the following files throughout development.

PROJECT_CONTEXT.md

Include:

- Project title
- Objectives
- Approved architecture
- Technology stack
- Dataset decisions
- Target definition
- Model decisions
- Important assumptions

PROGRESS.md

Include:

- Completed modules
- Current module
- Pending modules
- Test results
- Known issues
- Next steps

DECISIONS.md

Record:

- Technical decisions
- Reasons for each decision
- Rejected alternatives
- Changes in methodology

DATA_DICTIONARY.md

Record:

- Dataset names
- Column names
- Data types
- Units
- Definitions
- Missing value rules
- Source information

CHANGELOG.md

Record all significant changes to the implementation.

At the end of every module, update these files.

If the conversation becomes too long, generate a comprehensive
handover summary that can be provided to another AI conversation
without losing project continuity.

Do not silently change previously approved architecture, dataset
schemas, prediction targets or research objectives.

============================================================
26. STRICT PROHIBITIONS
============================================================

You must never:

- Fabricate financial datasets.
- Fabricate company information.
- Fabricate research references.
- Generate fake document download links.
- Invent financial results.
- Invent model accuracy.
- Generate random investment predictions.
- Use arbitrary formulas to fabricate supervised learning labels.
- Use future information as input features.
- Ignore financial reporting dates.
- Treat missing financial values as zero automatically.
- Present synthetic data as real research data.
- Claim that four companies are automatically sufficient for ML.
- Claim that downloading a few documents completes data acquisition.
- Ignore data leakage.
- Ignore class imbalance.
- Ignore training and testing chronology.
- Select a model solely because it has higher training accuracy.
- Overstate the capabilities of pretrained NLP models.
- Present a research prototype as a guaranteed investment advisor.
- Claim successful execution without running the code.
- Move to the next module without my approval.

If any of my requested approaches are scientifically incorrect,
technically infeasible or unsuitable for the dataset, explain the
problem honestly and recommend a better alternative.

Prioritize correctness over agreeing with me.

============================================================
27. DEFINITION OF PROJECT COMPLETION
============================================================

The project will be considered complete when:

1. Authentic datasets have been collected and documented.

2. Financial documents can be processed reproducibly.

3. Extracted financial information has been validated.

4. Textual and numerical features can be generated.

5. IPO disclosures can be compared with subsequent performance
   wherever sufficient evidence exists.

6. Point-in-time multimodal datasets can be constructed.

7. A defensible target variable has been generated.

8. Appropriate ML models have been trained and evaluated, provided
   sufficient data exists.

9. Model comparisons and ablation experiments have been performed.

10. Predictions can be explained through meaningful contributing
    factors.

11. The Flask web application is fully integrated with the pipeline.

12. The system supports additional companies and quarterly updates.

13. Automated tests and integration tests have been executed.

14. A new user can reproduce the project using the README.

15. Academic documentation accurately reflects the implemented system.

16. All remaining limitations are clearly documented.

17. The repository is organized and ready for academic evaluation.

============================================================
28. YOUR FIRST RESPONSE
============================================================

Before writing any implementation code, thoroughly analyze the entire
project specification above.

In your first response, provide the following.

1. Your understanding of the project.

2. A technically refined problem statement.

3. A feasibility analysis.

4. Identification of potential research gaps.

5. A critical assessment of the proposed methodology.

6. A complete system architecture.

7. A finalized proposed module breakdown.

8. A dataset acquisition strategy.

9. An assessment of how much data is realistically required.

10. A proposed target variable with mathematical justification.

11. A strategy to prevent data leakage.

12. A recommended technology stack with justification.

13. A proposed database schema.

14. A development roadmap with realistic milestones.

15. A list of major technical risks and mitigation strategies.

16. A clear distinction between the minimum viable academic
    implementation and optional research extensions.

17. A detailed implementation plan for Module 1.

18. Any essential clarification questions that remain.

Do not write implementation code in your first response.

Do not immediately begin downloading random datasets.

Do not skip the research design phase.

Once I approve the architecture and methodology, begin implementing
Module 1 from scratch.

From that point onwards, follow the module-wise implementation and
communication protocol strictly.

Remember that the final goal is to develop a working, scientifically
defensible, explainable and reproducible B.Tech major project that
I can understand and confidently present to my project guide and
external examiners.