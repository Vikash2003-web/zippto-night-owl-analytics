# Zippto Night Owl Data Analyst Project

## 1. Project Overview

This repository documents the Zippto Night Owl project from raw-data cleaning through executive reporting. It includes canonical order reconciliation, feature engineering, unit-economics analysis, the 12 original business questions, a randomized free-delivery experiment analysis, Power BI dashboard preparation, a CFO decision memo, and an AI judgment and reflection.

The project uses delivered orders for order-level and experiment demand analysis. Refunds, cancellations, test orders, duplicate records, and shared store-night costs are handled according to the definitions recorded in the existing reports.

## 2. Business Problem

Zippto Night Owl evaluates whether offering delivery service during night hours is economically viable and whether free delivery increases customer demand enough to justify the cost.

The main decision questions are:

- How do night-order economics compare with day-order economics?
- Which costs apply to delivered orders, and how should night-store cost be treated?
- Does free delivery increase night demand?
- Is the observed experiment effect statistically significant?
- How quickly does a demand effect fade?
- Should free delivery continue under the observed economics?

Night is defined as 00:00–04:00 IST. Day includes all other hours. The analysis period begins 2026-09-28 00:00 IST.

## 3. Dataset Description

### Raw source data

The raw data is preserved under `data/raw/`:

- `data/raw/orders.csv`
- `data/raw/customers.csv`
- `data/raw/riders.csv`
- `data/raw/stores.csv`
- `data/raw/experiment_assignment.csv`
- `data/raw/cost_rider_by_hour.csv`
- `data/raw/cost_sheet.json`
- `data/raw/questions.md`
- `data/raw/README.md`

The raw data remains unchanged. The cleaning report records that the raw source SHA-256 hashes match the archive and source manifest.

### Processed and analytical data

Important processed datasets include:

- `data/processed/orders.csv`
- `data/processed/canonical_orders.csv`
- `data/processed/feature_engineered_orders.csv`
- `data/processed/unit_economics_orders.csv`
- `data/processed/unit_economics_by_city.csv`
- `data/processed/unit_economics_by_hour.csv`
- `data/processed/unit_economics_by_store.csv`
- `data/processed/store_night_cost_allocation.csv`
- `data/processed/experiment_user_level_metrics.csv`
- `data/processed/experiment_weekly_results.csv`

The dashboard-facing CSV package is located at:

- `data/processed/dashboard_data/`

## 4. Project Architecture and Workflow (M1–M7)

| Milestone | Work completed |
|---|---|
| M1 | Raw data cleaning, timezone handling, duplicate and refund investigation, and data-quality audit |
| M2 | Canonical order reconciliation and preservation of legitimate refund records |
| M3 | Feature engineering and validation |
| M4 | Unit-economics analysis and experiment analysis |
| M5 | Power BI-ready dashboard datasets and PBIX dashboard |
| M6 | CFO decision memo |
| M7 | AI judgment and reflection |

## 5. Data Cleaning and Feature Engineering

### Data cleaning

The cleaning process:

- Distinguished timezone-naive app timestamps from UTC-stamped legacy POS timestamps.
- Treated app timestamps as IST and converted legacy POS UTC timestamps to IST.
- Standardized city names.
- Removed exact duplicate rows.
- Investigated duplicate order IDs rather than deleting every repeated ID.
- Retained legitimate negative-GMV refund records.
- Removed test and cancelled records according to the recorded cleaning policy.
- Preserved raw datasets unchanged.

The detailed cleaning and reconciliation evidence is in:

- `data/processed/cleaning_report.json`
- `data/processed/order_reconciliation_report.json`
- `data/processed/quarantined_order_conflicts.csv`

### Feature engineering

The feature-engineered dataset includes IST-derived:

- `order_date`
- `order_hour`
- `order_week`
- `hour_band`
- `is_night`
- `is_on_time`
- `net_gmv`
- `net_revenue`

Validation evidence is in:

- `data/processed/feature_engineering_report.json`
- `data/processed/feature_engineering_audit.json`

## 6. Unit Economics Methodology

The unit-economics period begins 2026-09-28 00:00 IST.

The delivered-order contribution-margin formula uses:

```text
Net Revenue =
0.22 × (GMV - discount) + delivery_fee

Contribution Margin =
Net Revenue
- rider cost
- ₹7 packaging cost
- allocated night-store cost
```

Rider cost uses the actual IST hour mapping in `data/raw/cost_rider_by_hour.csv`.

Night-store cost is ₹2,300 per night-enabled store-night. It applies to every eligible store-night since launch, including store-nights with zero delivered night orders. Zero-order store-night cost is kept separately and is not assigned to an order or fabricated hour.

The validated unit-economics reports are:

- `data/processed/unit_economics_report.json`
- `data/processed/unit_economics_orders.csv`
- `data/processed/unit_economics_by_city.csv`
- `data/processed/unit_economics_by_hour.csv`
- `data/processed/unit_economics_by_store.csv`
- `data/processed/store_night_cost_allocation.csv`

## 7. SQL Business Analysis

The original 12 business questions and their definitions are in `data/raw/questions.md`.

The SQL and report outputs are:

- `data/processed/business_questions_queries.sql`
- `data/processed/business_questions_report.json`
- `data/processed/business_questions_report.md`

The SQL file contains calculations for the 12 questions. The report distinguishes delivered orders, linked refund GMV, duplicate counts, UTC timestamps, experiment denominators, and night/day bands.

## 8. Free Delivery Experiment Results

The experiment uses one user-level observation per randomly assigned customer:

- 20,902 users in control.
- 21,098 users in free delivery.
- All assigned users are retained in the denominator, including users with no night orders.

Verified findings include:

- Free delivery increased night orders per assigned user by 14.85%.
- Conversion increased by 0.35 percentage points, but was not statistically significant (`p=0.377`).
- The estimated contribution-margin impact was -₹19.17 per assigned user.
- The demand lift faded to approximately zero by week 8.
- Zero-order store-night overhead remained separate at ₹36,800.

Experiment evidence is in:

- `data/processed/experiment_analysis_report.json`
- `data/processed/experiment_analysis_report.md`
- `data/processed/experiment_weekly_results.csv`
- `data/processed/experiment_user_level_metrics.csv`

## 9. Power BI Dashboard Pages

The PBIX file is located at:

- `data/processed/dashboard_data/Zippto_Night_Owl_Dashboard.pbix`

The saved dashboard contains four pages:

1. **Executive Overview**
2. **Night Owl – Unit Economics Analysis**
3. **Free Delivery Experiment – Impact Analysis**
4. **Delivery Performance – Operational Analysis**

The dashboard CSV source package is under `data/processed/dashboard_data/`, and the complete column/table dictionary is:

- `data/processed/power_bi_data_dictionary.md`

Dashboard package validation is in:

- `data/processed/dashboard_data/power_bi_validation.csv`

## 10. Key Business Findings

- Night contribution margin per delivered order is -₹22.78.
- Day contribution margin per delivered order is ₹97.17.
- Free delivery increased night orders per assigned user by 14.85%.
- The 0.35 percentage-point conversion increase was not statistically significant.
- Free delivery reduced contribution margin by ₹19.17 per assigned user.
- The demand effect faded to approximately zero by week 8.
- ₹36,800 of zero-order store-night overhead must be reported separately.

## 11. CFO Decision Memo

The executive decision document is:

- `reports/CFO_Decision_Memo.md`

The memo recommends not continuing blanket free delivery under the measured economics. It also identifies targeted, margin-controlled follow-up as the next appropriate evaluation option.

## 12. AI Judgment and Reflection

The project-level AI review is:

- `reports/AI_Judgment_and_Reflection.md`

It documents where AI helped, validation performed, actual project corrections, human judgment requirements, and responsible-use limitations.

## 13. Project Folder Structure

```text
.
├── README.md
├── data/
│   ├── raw/
│   │   ├── orders.csv
│   │   ├── customers.csv
│   │   ├── riders.csv
│   │   ├── stores.csv
│   │   ├── experiment_assignment.csv
│   │   ├── cost_rider_by_hour.csv
│   │   ├── cost_sheet.json
│   │   ├── questions.md
│   │   └── README.md
│   └── processed/
│       ├── canonical_orders.csv
│       ├── feature_engineered_orders.csv
│       ├── unit_economics_orders.csv
│       ├── unit_economics_by_city.csv
│       ├── unit_economics_by_hour.csv
│       ├── unit_economics_by_store.csv
│       ├── store_night_cost_allocation.csv
│       ├── business_questions_report.json
│       ├── business_questions_report.md
│       ├── business_questions_queries.sql
│       ├── experiment_analysis_report.json
│       ├── experiment_analysis_report.md
│       ├── experiment_weekly_results.csv
│       ├── experiment_user_level_metrics.csv
│       ├── power_bi_data_dictionary.md
│       └── dashboard_data/
│           ├── Zippto_Night_Owl_Dashboard.pbix
│           └── dashboard CSV files
├── src/
│   ├── validate_existing_data.py
│   └── reproduce_business_questions.py
├── requirements.txt
└── reports/
    ├── CFO_Decision_Memo.md
    ├── AI_Judgment_and_Reflection.md
    └── FINAL_PROJECT_AUDIT.md
```

## 14. Power BI Setup and Refresh Instructions

### Open the existing dashboard

1. Open `data/processed/dashboard_data/Zippto_Night_Owl_Dashboard.pbix` in Power BI Desktop.
2. Verify that the PBIX opens successfully and that the four dashboard pages are available.
3. Check the four data tables used by the report before refreshing.

### Locate the CSV sources

The dashboard uses CSV files located in `data/processed/dashboard_data/`. The main source groups are:

- Executive KPIs: `executive_overview_kpis.csv`
- Executive city view: `executive_city_performance.csv`
- Night economics: `night_economics_summary.csv`, `night_economics_city.csv`, `night_economics_hour.csv`, `night_economics_store.csv`
- Store-night cost: `store_night_allocation.csv`, `store_night_overhead.csv`
- Experiment: `experiment_summary.csv`, `experiment_weekly.csv`, `experiment_user_level_metrics.csv`
- Delivery performance: `delivery_performance.csv`

Definitions and column descriptions are in `data/processed/power_bi_data_dictionary.md`.

### Refresh or reconnect data

1. In Power BI Desktop, open **Transform data** and review the file paths for each CSV query.
2. If the project is moved, replace absolute or stale local file paths with the corresponding `data/processed/dashboard_data/<CSV_FILE>.csv` path.
3. Keep the CSV filenames unchanged. Renaming an input without updating Power Query can break the refresh.
4. Use **Close & Apply** after reconnecting sources.
5. Use **Refresh** and verify row counts against `power_bi_validation.csv`.

### Manual setup requirements

- Power BI Desktop is required to open or refresh the `.pbix` file.
- The CSV source folder must remain available on the local system.
- Power BI credentials are not required for local CSV refresh.
- The PBIX should not be edited while source CSV files are missing or locked.
- Review `power_bi_validation.csv` after refresh instead of assuming visual calculations remain reconciled.

## 15. Tools and Technologies

- Python for read-only validation and reproducibility scripts
- SQL for reproducible business-question calculations
- DuckDB for local SQL execution and validation
- pandas for the original project transformations (the unavailable ETL source code is not part of this pipeline)
- CSV data sources
- Power BI Desktop and PBIX dashboard design
- Markdown for reports and project documentation
- SHA-256 source manifests for preservation checks
- JSON reports for auditable analysis outputs

## Validation and Reproducibility Status

### Run the read-only pipeline

From the project root, install the verified dependency and run both scripts:

```powershell
python -m pip install -r requirements.txt
python src\validate_existing_data.py
python src\reproduce_business_questions.py
```

Both scripts print JSON results to the console and do not write or overwrite project data or analysis outputs. The validation script checks source hashes, saved dataset relationships, feature calculations, unit-economics and experiment reconciliations, dashboard validations, and PBIX package structure. The business-question script executes the saved DuckDB SQL and checks results against the existing report.

### Reproducibility limits

- The original cleaning, canonicalization, feature-generation, and unit-cost allocation ETL scripts are unavailable. The pipeline validates those saved outputs but does not regenerate them.
- Q1–Q9 and Q11–Q12 are re-executed from the saved SQL. Q10 is recomputed from the saved cleaning and reconciliation report counts because the cleaning ETL is unavailable.
- The experiment script validates descriptive user-level totals; it does not rerun the M4 confidence intervals, statistical tests, or weekly trend inference.
- Unit economics are reconciled from the saved order-level output and cost allocation, not rebuilt from raw cost inputs.
- Opening or refreshing the PBIX requires Power BI Desktop.
- Git repository metadata is not present in this workspace.
