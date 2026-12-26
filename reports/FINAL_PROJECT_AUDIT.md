# Zippto Night Owl — Final Project Audit

**Audit scope:** M1–M7 workspace deliverables
**Audit mode:** Read-only; no source data or existing analysis results modified
**Audit status:** **CONDITIONAL PASS**

## Summary

The project has complete analytical data, reports, experiment analysis, Power BI dashboard package, PBIX, business deliverables, root setup documentation, a verified dependency manifest, and read-only Python validation/reproduction scripts. Original ETL source code is still unavailable, and Git repository metadata is absent.

## 1. Data

| Check | Status | Evidence / result |
|---|---|---|
| Raw data remains unchanged | PASS | The 9 raw source files listed in `data/processed/cleaning_report.json` have SHA-256 hashes matching the report’s raw-input manifest. |
| Canonical cleaned dataset exists | PASS | `data/processed/canonical_orders.csv`; 335,647 rows, 16 columns, 0 duplicate order IDs. |
| Feature-engineered dataset exists | PASS | `data/processed/feature_engineered_orders.csv`; 335,647 rows, 24 columns, 0 duplicate order IDs. |
| Data-quality reports exist | PASS | `cleaning_report.json`, `order_reconciliation_report.json`, `feature_engineering_report.json`, and `feature_engineering_audit.json` exist. |
| Canonical reconciliation quarantine | PASS | `quarantined_order_conflicts.csv` exists with 0 quarantined records. |

## 2. Analysis

| Check | Status | Evidence / result |
|---|---|---|
| Unit-economics reports exist | PASS | `unit_economics_report.json`, `unit_economics_by_city.csv`, `unit_economics_by_hour.csv`, `unit_economics_by_store.csv`, `unit_economics_orders.csv`, and `store_night_cost_allocation.csv` exist. |
| All 12 business questions answered | PASS | `data/processed/business_questions_report.json` contains 12 question entries; `business_questions_report.md` documents Q1–Q12. |
| SQL queries present | PASS | `data/processed/business_questions_queries.sql` exists. |
| Experiment analysis present | PASS | `experiment_analysis_report.json` and `experiment_analysis_report.md` exist. |
| Experiment output tables present | PASS | `experiment_weekly_results.csv` and `experiment_user_level_metrics.csv` exist. |
| Experiment validation passed | PASS | M4 report records PASS overall and retains 42,000 assigned users, including 33,032 with zero night orders. |

## 3. Power BI

| Check | Status | Evidence / result |
|---|---|---|
| Dashboard CSV package exists | PASS | `data/processed/dashboard_data/` contains 13 project CSV files. |
| Data dictionary exists | PASS | `data/processed/power_bi_data_dictionary.md` exists with table and column descriptions. |
| Validation CSV exists | PASS | `data/processed/dashboard_data/power_bi_validation.csv` contains 12 PASS checks. |
| PBIX exists and is saved | PASS | `data/processed/dashboard_data/Zippto_Night_Owl_Dashboard.pbix` exists, is 1,206,675 bytes, and has a valid ZIP/PBIX package signature with 47 package entries. |
| Dashboard pages documented | PASS | The PBIX contains 4 report pages: Executive Overview; NIGHT OWL — UNIT ECONOMICS ANALYSIS; FREE DELIVERY EXPERIMENT — IMPACT ANALYSIS; and DELIVERY PERFORMANCE — OPERATIONAL ANALYSIS. |
| Dashboard visuals documented | PASS | The PBIX contains 32 visual definitions. The inventory is 16 Executive Overview visuals, 4 unit-economics visuals, 5 experiment visuals, and 7 delivery-performance visuals. |
| Dashboard package reconciles reports | PASS | The validation CSV confirms 4-city net GMV, Night/Day economics, 912 store-night allocations, 16 zero-order store-nights, 42,000 users, and 173,726 since-launch delivered orders. |

Visual inventory by type:

| Page | Visual types |
|---|---|
| Executive Overview | 6 cards, 3 clustered column charts, 2 clustered bar charts, 1 hundred-percent stacked bar chart, 3 slicers, 1 text box |
| Night Owl — Unit Economics Analysis | 2 clustered bar charts, 1 clustered column chart, 1 text box |
| Free Delivery Experiment — Impact Analysis | 3 clustered column charts, 1 line chart, 1 text box |
| Delivery Performance — Operational Analysis | 3 clustered column charts, 1 clustered bar chart, 1 slicer, 1 list slicer, 1 text box |

## 4. Business Deliverables

| Check | Status | Evidence / result |
|---|---|---|
| CFO memo exists | PASS | `reports/CFO_Decision_Memo.md` exists and includes Executive Summary, Night vs Day Unit Economics, Free Delivery Experiment Results, Key Business Risks, Final Business Recommendation, and validation. |
| AI reflection exists | PASS | `reports/AI_Judgment_and_Reflection.md` exists and includes all five required sections. |

## 5. Reproducibility

| Check | Status | Evidence / result |
|---|---|---|
| Python validation/reproduction scripts exist | PASS | `src/validate_existing_data.py` and `src/reproduce_business_questions.py` exist and were executed. |
| SQL file exists | PASS | `data/processed/business_questions_queries.sql` exists. |
| `requirements.txt` exists | PASS | Root manifest contains only the verified DuckDB dependency (`duckdb==2.0.1`). |
| `README.md` setup and execution instructions exist | PASS | Root README documents installation, script execution, project layout, and Power BI refresh setup. |
| Existing data products validate reproducibly | PASS | The validation script checks hashes and reconciles saved outputs; business-question SQL Q1–Q9 and Q11–Q12 is executable and Q10 is derived from saved audit counts. |
| Original ETL is reproducible | FAIL | Source code to rebuild cleaning, canonicalization, feature engineering, and unit-cost allocation outputs is unavailable; the scripts validate but do not regenerate those products. |

## 6. GitHub Readiness

| Check | Status | Evidence / result |
|---|---|---|
| `.git` repository metadata exists | NOT FOUND | No `.git` directory or Git repository metadata was found. |
| Missing core project files checked | PASS | Root README, requirements manifest, and two executable Python scripts are present. |
| Temporary files | PASS | No `.tmp`, `.bak`, `.log`, `.lnk`, or archive/ZIP workspace files were found outside the designated PBIX and data directories. |
| Secrets or credentials exposed | PASS | Read-only text-file credential scan found no API keys, passwords, tokens, bearer credentials, AWS access-key patterns, or GitHub credential patterns. |
| Source data modified by audit | PASS | This audit is read-only; no source, canonical, feature, experiment, unit-economics, or report file was modified. |
| Existing analysis results modified by audit | PASS | No existing result was recalculated or overwritten. |
| GitHub-ready packaging | FAIL | Setup documentation, dependency manifest, and read-only scripts are present, but Git metadata is absent and original ETL sources are unavailable. |

## Remaining Issues

1. **Restore or author the original ETL sources** if the project must regenerate cleaning, canonicalization, feature engineering, and unit-economics outputs from raw inputs. The current scripts validate those outputs, not rebuild them.
2. **Initialize Git metadata** when the project is ready to be published or commit the workspace to a repository.
3. **Power BI refresh and experiment inferential analysis remain manual/unreproduced:** Power BI Desktop is required, and the M4 confidence intervals/tests are not recalculated by the current scripts.

## Final Audit Summary

**Result: CONDITIONAL PASS**

The project is complete as an analytical and reporting deliverable: data, reports, experiment analysis, Power BI package, PBIX, CFO memo, AI reflection, setup README, dependency manifest, and read-only scripts are present. The PBIX is valid and contains four pages and 32 visual definitions. The scripts were run to validate data and reproduce the business-question queries. Raw and existing analysis files remain unchanged.

The project is **not fully reproducible from raw input yet** because original ETL sources and experiment inference code are unavailable. GitHub publication also requires initializing Git metadata. These are the remaining issues.
