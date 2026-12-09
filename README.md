# Place Laurier — Marketplace Investment Due Diligence

**Marché Nordique Capital (MNC)**  
**Sprint 1 · Data Analyst**

| Project Information | Details |
|---|---|
| Author | Matthew Braithwaite |
| Institution | Vanier College |
| Program | LEA.EU — Data Science & AI |
| Course | 420-977-VA — AI Development Project |
| Instructor | Steve Ataky, Ph.D. |
| Sprint | Sprint 1 — Data Analyst |
| Analysis period | January 2024 – December 2025 |

---

## 1. Business Context

Marché Nordique Capital is evaluating a potential investment in Place Laurier, a fictional Québec online marketplace connecting customers with third-party sellers.

The marketplace dataset contains 75,000 distinct orders, 32,000 customer records and 1,200 sellers over a two-year period.

As the data analyst, my responsibility was to assess the reliability of the available data, investigate the marketplace's commercial and operational performance, answer the investment committee's twenty business questions and provide evidence-supported recommendations.

The objective was not simply to generate statistics, but to provide meaningful business intelligence that could support the investment committee's decision-making process.

## 2. Project Objectives

- Explore and understand the relational data model using SQL.
- Identify, investigate and remediate data-quality defects.
- Preserve the original source data and document corrective actions.
- Build a validated order-level analytical fact table.
- Conduct exploratory data analysis and statistical hypothesis testing.
- Answer all twenty investment committee questions.
- Develop prioritized business recommendations supported by analytical evidence.
- Establish a reproducible and independently tested analytical data product.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analytical development |
| pandas | Data manipulation, cleaning and feature engineering |
| NumPy | Numerical operations and validation |
| PostgreSQL / Neon | Relational data storage and SQL exploration |
| SciPy | Statistical hypothesis testing |
| statsmodels | Regression modelling and statistical inference |
| Matplotlib / Seaborn | Data visualization |
| PyArrow / Parquet | Analytical dataset serialization |
| Jupyter Notebook | Reproducible analytical workflow |
| pytest | Automated data-quality and data contract testing |
| Streamlit | Dashboard development |
| Git / GitHub | Version control and project management |

The local development and testing environment uses Python 3.14.6.

## 4. Data Architecture

The source dataset consists of seven relational tables:

| Table | Business purpose |
|---|---|
| orders | Order information, statuses and operational timestamps |
| order_items | Products, quantities, transaction prices, freight and sellers |
| customers | Customer identifiers and geographical attributes |
| products | Product information, categories and list prices |
| payments | Recorded payment transactions |
| reviews | Customer review scores and comments |
| sellers | Marketplace seller information |

The analytical workflow follows this structure:

```text
Raw CSV files / Neon PostgreSQL
              |
              v
       SQL Exploration
              |
              v
     Data-Quality Investigation
              |
              v
       Validated Cleaning
              |
              v
       Feature Engineering
              |
              v
       Order Fact Table (F)
              |
              v
       Parquet Data Contract
              |
              v
    Exploratory & Statistical Analysis
              |
              v
  Investment Committee Recommendations
```

The resulting order fact table contains:

| Metric | Result |
|---|---:|
| Orders | 75,000 |
| Columns | 48 |
| Cleaned order item records | 100,545 |
| Financially eligible orders | 71,672 |
| Data granularity | One row per order |
| Export format | Parquet |

Orders without valid item records are retained for appropriate non-financial analyses but excluded from financial KPIs.

## 5. Data-Quality Methodology

My background in quality engineering influenced the approach taken throughout this project.

Rather than immediately correcting unexpected values, I investigated the underlying defect, evaluated its potential business impact and selected a corrective action supported by the available evidence.

The cleaning process followed four principles:

1. Material data-quality defects should be investigated and addressed.
2. The objective is trustworthy data, not artificially perfect data.
3. Every transformation requires justification supported by evidence.
4. Investigation depth should be proportional to business impact, risk and uncertainty.

Eleven data-quality concerns were investigated, documented and addressed through evidence-supported corrective actions.

Examples include duplicate records, placeholder prices, invalid quantities, negative freight values, inconsistent product categories, invalid delivery timestamps and missing payment information.

Where appropriate, incomplete or questionable records were retained and flagged rather than removed entirely.

All corrective actions are documented in `data/cleaning_log.csv`.

## 6. Key Business Findings

| Business area | Finding |
|---|---|
| Commercial growth | GMV increased by 25.67% year over year, with seasonally adjusted growth of 25.76%. |
| Customer value | Repeat buyers represent 26.76% of purchasing customers but generate 68.40% of GMV. |
| Customer acquisition | Promotional customers have a 17.82% repeat purchase rate within 180 days, compared with 29.46% for organic customers. |
| Seller concentration | The largest seller represents 5.36% of GMV, while 260 sellers are required to reach 80%. |
| Delivery reliability | Only 70.55% of deliveries with known outcomes arrive on time. |
| Order cancellations | Orders approved after 48 hours are 8.45 times as likely to be canceled as orders approved within 48 hours. |
| Payment strategy | The apparent BNPL basket-size advantage becomes negligible after accounting for eligibility requirements. |
| Customer satisfaction | Reviewed late deliveries are 6.28 times as likely to receive a negative review. |

### Overall Assessment

Place Laurier demonstrates encouraging commercial growth and benefits from a relatively diversified seller network. However, delivery reliability, customer retention and operational efficiency represent important areas of concern.

My recommendations focus on addressing these weaknesses through targeted investigations, operational monitoring and measurable pilot initiatives before committing to larger investments.

The complete analysis contains twenty business questions, ten ranked recommendations, twelve additional data requirements and documented analytical limitations.

The bilingual executive report is available in `docs/executive_summary.pdf`.

## 7. Repository Structure

```text
sprint1-place-laurier-braithwaite/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
│
├── app/
│   └── dashboard.py
│
├── data/
│   ├── raw/                       # Authorized local source files
│   ├── cleaning_log.csv
│   └── order_fact.parquet         # Locally generated analytical dataset
│
├── docs/
│   ├── Sprint1_Brief_Place_LaurierV1.pdf
│   ├── executive_summary.pdf
│   └── deploy_guide.md
│
├── notebooks/
│   ├── 00_student_template.ipynb
│   └── eda_place_laurier.ipynb
│
├── sql/
│   ├── schema.sql
│   └── eda_queries_examples.sql
│
├── src/
│   ├── data_access.py
│   └── load_to_neon.py
│
└── tests/
    ├── test_data_quality.py
    └── test_order_fact.py
```

The structure above represents the working project. Restricted datasets must be obtained through an authorized source and stored locally rather than distributed publicly.

Instructor-only solutions, data generators and ground-truth reference files are not required to execute the student analysis.

## 8. Installation and Execution

### 8.1 Clone the Repository

```bash
git clone https://github.com/mbraithwaite87/sprint1-place-laurier-braithwaite.git
cd sprint1-place-laurier-braithwaite
```

### 8.2 Create a Virtual Environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 8.3 Install Dependencies

```bash
python -m pip install -r requirements.txt
python -m pip check
```

### 8.4 Configure Data Access

Place the seven authorized source CSV files in `data/raw/`.

For Neon PostgreSQL access, copy `.env.example` to `.env` and configure the database connection.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux / macOS:

```bash
cp .env.example .env
```

The database connection requires authorized credentials:

```text
DATABASE_URL=postgresql://USERNAME:PASSWORD@HOST/DATABASE?sslmode=require
```

The data-access module supports both CSV and PostgreSQL sources. The notebook's SQL exploration and database connection cells require an authorized Neon connection.

Never commit the actual `.env` file or database credentials.

### 8.5 Execute the Analytical Notebook

```bash
jupyter lab notebooks/eda_place_laurier.ipynb
```

Restart the notebook kernel and execute all cells in sequence.

The notebook generates the cleaning log, analytical fact table, exploratory visualizations, statistical results and business recommendations.

Generated analytical files include:

```text
data/cleaning_log.csv
data/order_fact.parquet
```

### Reproducibility Validation

On December 9, 2026, I performed an independent reproducibility test by cloning the repository into a separate directory, creating a fresh Python virtual environment and installing the declared dependencies.

The complete notebook executed successfully using Jupyter nbconvert, without relying on the original development environment.

All twelve executed automated tests passed, with two expected skips requiring instructor-only ground-truth data. All seven business and dataset regression metrics matched the original development baseline.

This validation provides evidence that the analytical workflow is reproducible in a fresh Windows environment using Python 3.14.6 and authorized database access.

## 9. Quality Assurance and Automated Testing

Quality assurance is organized into three complementary layers.

| Layer | Purpose |
|---|---|
| Source data integrity | Verify the integrity of the instructor-provided raw dataset. |
| Transformation integrity | Validate cleaning operations, feature engineering, joins and financial reconciliation within the notebook. |
| Data product integrity | Independently validate the exported analytical fact table. |

### Execute the Test Suite

After generating the analytical fact table:

```bash
python -m pytest tests/ -v
```

### Latest Local Test Results

| Metric | Result |
|---|---:|
| Tests collected | 14 |
| Passed | 12 |
| Skipped | 2 |
| Failed | 0 |
| Execution time | 2.98 seconds |

The two skipped tests require instructor-only ground-truth information that was not distributed with the student package.

The original instructor-provided tests remain unchanged.

### Independent Data Contract Tests

The additional test suite, `tests/test_order_fact.py`, validates:

- Parquet availability and readability.
- Unique and non-null order identifiers.
- Retention of all distinct source orders.
- Required analytical columns.
- Financial eligibility rules.
- Order-value reconciliation.
- Invalid delivery timestamp handling.
- Review score validity.
- Payment availability consistency.

All nine independent data contract tests passed during local execution.

## 10. Analytical Methodology

Statistical methods were selected based on the business question, variable types and distribution characteristics.

The analysis includes:

- Descriptive statistics and distribution analysis.
- Seasonal regression modelling.
- Customer cohort and retention analysis.
- Confidence intervals and hypothesis testing.
- Welch's t-test and Mann–Whitney U tests.
- Chi-square tests and relative risk.
- Cohen's d, Cliff's delta and Cramér's V.
- Spearman rank correlation.
- Kruskal–Wallis tests.
- Lorenz curves and the Gini coefficient.
- Seller performance monitoring using historical control limits.
- Regression models accounting for regional differences.

Statistical significance was interpreted alongside effect sizes, business relevance and analytical limitations.

## 11. Privacy and Law 25

The course dataset is a fictional marketplace dataset provided for educational purposes. However, the assignment treats customer-level geographical and language information as personal data requiring appropriate handling.

The analysis processes customer identifiers, city information, postal Forward Sortation Areas (FSA), language preferences, geographical regions and customer-linked transaction records.

Business findings are reported using aggregated statistics rather than identifiable customer-level records.

The project's intended publication policy is to:

- Keep restricted raw and processed customer-level records outside public distribution.
- Avoid publishing individual customer records and identifiable review information.
- Aggregate data before reporting and visualization.
- Keep database credentials outside version control.
- Use authorized database connections for analytical access.
- Review notebook outputs for customer-level information before public publication.

Public distribution of the supplied synthetic educational
dataset has been confirmed as acceptable by the course instructor.

Database credentials remain excluded from version control.
Business findings are presented using aggregated statistics,
and the same publication practices should not be assumed
appropriate for real-world personal data.

## 12. AI Usage and Analytical Ownership

Generative AI was used as a collaborative technical and analytical assistant throughout this project.

My approach was to use AI to support development while maintaining responsibility for understanding the business requirements, evaluating the methodology, reviewing the code and interpreting the results.

| Activity | AI assistance | Student responsibility |
|---|---|---|
| Requirements analysis | Clarification and organization | Review and confirm assignment requirements |
| SQL exploration | Query suggestions and technical explanations | Execute queries and validate results |
| Data-quality investigation | Investigation strategies and corrective alternatives | Evaluate evidence and approve corrective actions |
| Python development | Code generation, refinement and troubleshooting | Review, understand and execute the implementation |
| Statistical analysis | Method selection, code and interpretation assistance | Evaluate assumptions, results and business relevance |
| Automated testing | Test design and implementation assistance | Review assertions, execute tests and investigate failures |
| Business recommendations | Organization and drafting assistance | Validate findings and approve recommendations |
| Documentation | Drafting, editing and executive report design | Verify accuracy and approve final content |

AI assistance included both the generation of new implementation code and the refinement of existing approaches.

Analytical conclusions were evaluated against actual SQL queries, notebook outputs, statistical results and validation checks rather than accepted solely on the basis of AI-generated explanations.

I remain responsible for the submitted implementation and its analytical conclusions.

## 13. Limitations and Analytical Honesty

The analysis is based on observational data and does not establish causal relationships.

Important limitations include incomplete review and payment coverage, estimated transaction prices, invalid source records, unobserved confounding variables and a limited historical observation period.

GMV represents transaction value and should not be interpreted as marketplace revenue or profitability.

Several initial observations changed after further investigation:

- Laurier fulfillment appeared slower overall but was faster within individual regions, demonstrating Simpson's paradox.
- BNPL appeared to increase basket size until eligibility requirements were considered.
- Credit-card orders were statistically significantly larger, but the standardized effect size was very small.
- Furniture received relatively low review scores even when delivered on time, suggesting that delivery reliability alone may not explain customer dissatisfaction.

These findings demonstrate the importance of understanding business context before interpreting technically correct statistical results.

## 14. Future Development

Potential improvements include:

- MNC-branded interactive Streamlit dashboard.
- Containerized application deployment using Docker.
- Google Cloud Platform deployment.
- Additional data-quality regression coverage.
- Continuous integration for automated validation.
- Further investigation of operational and customer retention risks.

These improvements are separate from the currently validated local analytical functionality.

---

## Author

**Matthew Braithwaite**  
AI & Data Science Student | Quality Engineering Professional

This project was developed as part of the AI Development Project course at Vanier College.

*Evidence → Finding → Business Impact → Recommendation.*