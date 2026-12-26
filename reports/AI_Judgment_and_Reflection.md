# AI Judgment and Reflection

## Purpose

This document reflects on the AI-assisted analysis completed across M1–M7 of the Zippto Night Owl project. It distinguishes verified project activities from unsupported conclusions and records the actual corrections made during the work.

## 1. Where AI Helped

### Data cleaning and validation

AI assisted with the fresh audit of the raw orders data, timezone handling, exact-row and order-ID duplicate analysis, refund preservation, city standardization, canonical reconciliation, and the production of cleaning and validation reports. The raw source datasets remained separate from the generated processed datasets.

### Python/SQL analysis

AI used Python for repeatable aggregation and reconciliation, and created SQL calculations for the 12 business questions. The SQL was also executed against the CSV inputs with DuckDB for result checking where practical. Python was used to compare report totals and source data rather than to replace source-report definitions.

### Feature engineering

AI created the IST-derived date/hour/week, night band, night flag, on-time flag, net GMV, and net-revenue fields in the feature-engineered dataset. The calculations were validated against existing canonical and feature-engineering reports.

### Experiment analysis

AI created user-level experiment metrics, including assigned-user denominators, conversion, night orders per assigned user, AOV, and order-attributed contribution margin. It also produced weekly experiment results and used user-level or user-clustered inference methods, rather than treating individual orders as independent observations.

### Power BI dashboard development

AI prepared a `dashboard_data` package containing executive KPIs and city views, night economics, store-night allocation and overhead, experiment results, delivery performance, and a Power BI data dictionary. Tables were copied or derived from validated existing reports and datasets.

### Business recommendations

AI produced evidence-based recommendations by connecting unit economics, experiment lift, statistical significance, and novelty findings. The principal recommendation was not to continue blanket free delivery under the observed economics.

## 2. How AI Outputs Were Verified

### Reconciliation with source datasets

The project used source hashes and existing report manifests to confirm that raw, canonical, feature, experiment, and unit-economics inputs were not overwritten or changed. The dashboard package was checked against the existing unit-economics and M4 reports.

### SQL and Python validation

Python calculations were used to aggregate delivered orders, night orders, GMV, refunds, experiment outcomes, and weekly results. SQL was created for the 12 business questions and executed with DuckDB for the query definitions that could be validated in the environment. Reconciliation scripts compared totals, denominators, row counts, and unique IDs.

### Metric consistency checks

Verified figures were compared across reports, including:

- Night contribution margin per order of -₹22.78.
- Day contribution margin per order of ₹97.17.
- Night and day delivered-order counts.
- Net revenue and unit-economics totals.
- 29,343 night delivered orders and 173,726 delivered orders since launch.
- 42,000 assigned experiment users.
- 33,032 zero-night-order users in the M4 user-level output.
- ₹36,800 of unallocated zero-order store-night overhead.

### Experiment statistical validation

Experiment validation included:

- Assignment and customer record integrity.
- A 50:50 sample-ratio check.
- Control and free-delivery balances on city and signup tenure.
- All assigned users retained in denominators.
- User-level conversion and order-frequency tests.
- 95% confidence intervals.
- A user-cluster bootstrap for AOV and contribution margin per night order.
- A customer-clustered weekly novelty trend.
- Separation of order-attributed contribution margin from shared zero-order overhead.

### Dashboard reconciliation with reports

The M5 package was checked for exact city net-GMV sums, Night/Day contribution margin totals, 912 store-night allocation rows, 16 zero-order store-nights, 42,000 experiment users, 29,343 night orders, and 173,726 delivered orders since launch. The source datasets used by the dashboard preparation were checked against existing SHA-256 manifests.

## 3. AI Mistakes and Corrections

The following are actual implementation or reporting mistakes encountered during the project.

### M5 executive conversion lift label

**Initial issue:** The executive KPI preparation initially risked presenting the experiment's full **14.85% night orders-per-user lift** in the wrong field, under an ambiguous “experiment conversion lift” label. Conversion lift and order-frequency lift are different metrics.

**Why it was incorrect:** The M4 report distinguishes:

- Conversion lift: +1.6675% relative or +0.3531 percentage points.
- Night orders per assigned user: +14.85%.

Using 14.85% as conversion lift would merge two separate experiment measures.

**Identification and correction:** Reconciliation against `experiment_analysis_report.json` identified the difference. The executive KPI was corrected to use **1.6675307369645065% relative conversion lift** for the conversion KPI, while the 14.85% result was retained under its own user-level order-frequency KPI.

### M5 zero-order store-night overhead reconciliation

**Initial issue:** A first final reconciliation assertion treated unallocated overhead as an additive amount to combined arm order-attributed contribution margin.

**Why it was incorrect:** The M3 unit-economics report defines the total Night contribution margin as order-attributed or reported Night CM, already incorporating the ₹36,800 unallocated overhead. In the M4 arm-level view, that shared overhead was intentionally not assigned to either arm. The combined arm CM therefore reconciles to system Night CM after subtracting the separate shared amount, not by adding it a second time.

**Identification and correction:** Direct recomputation of the Night unit-economics orders identified that total order-attributed Night CM was -₹631,513.50 and system Night CM was -₹668,313.50. The reconciliation was corrected to:

`-₹631,513.50 - ₹36,800.00 = -₹668,313.50`

The dashboard and dictionary continue to display zero-order overhead separately rather than inventing an arbitrary treatment-arm allocation.

### M6 memo validation implementation

**Initial issue:** The first validation script compared an exact 14.85% rounded expectation too loosely and failed a calculated-demand-lift check.

**Why it was incorrect:** The source value is 14.854997818945147%, which should be checked against tolerance or rounded for presentation. The initial validation used an exact rounded comparison rather than preserving the report precision and reporting 14.85%.

**Identification and correction:** The validation was rerun against the exact M4 source value with an appropriate tolerance. The memo continued to display the approved rounded value, 14.85%.

### Business-questions SQL validation

**Initial issue:** While executing the SQL created for M2's 12 business questions, the Q6 query returned a DuckDB `BinderException` because `local_ts` was referenced in the hour-band expression but not included in the `GROUP BY` expression.

**Why it was incorrect:** The SQL used a select alias conceptually but did not express the underlying grouped timestamp calculation in the `GROUP BY` clause consistently for DuckDB.

**Identification and correction:** The query was corrected to calculate the hour-band expression directly in `GROUP BY`. The SQL was then rerun; Q1–Q9 and Q11–Q12 outputs reconciled to the reported Python calculations. The M5 and M6 work did not change those underlying results.

### Clarification of refund cohort timing

**Initial issue:** Refund rows have refund-event timestamps that differ from the original delivered parent timestamps. A naive earlier interpretation could count refunds using their own timestamps instead of their parent orders.

**Why it required correction:** The original business definition says “since launch” applies to orders placed since launch. Refund rows are separate negative records linked to delivered parents.

**Identification and correction:** The 10,005 refund rows were linked to 10,005 delivered parents. The 5,677 refund-parent cohort was distinguished from the 5,710 refunds whose own event timestamps occurred since launch. The 33 mismatches were identified as refund events after launch for pre-launch parent orders and were excluded from the since-launch order cohort. Refund and night/day analysis used the parent order's city, cohort date, and band.

These incidents were caught through source reconciliation, report cross-checking, or SQL/test execution. They do not indicate that any source dataset was modified; the corrections affected generated analysis or presentation artifacts.

## 4. Human Judgment

AI can calculate, aggregate, format, test, and compare, but it cannot by itself determine whether an organization should accept a commercial risk. The following decisions required human judgment:

- Whether a blanket free-delivery expansion is financially acceptable.
- Whether a strategically narrow pilot is preferable to a temporary controlled test.
- What margin guardrails, target populations, offer durations, or retention thresholds a future pilot should use.
- Whether to prioritize demand acquisition, lifetime value, competitive positioning, or near-term contribution margin.
- Whether a statistically significant order-frequency increase is commercially meaningful when conversion evidence is weak and costs are higher.

AI recommendations were not accepted without verification because existing reports and source data define the economic and experiment assumptions. Human review should also consider factors not present in the provided data, such as operational capacity, customer lifetime value, competitive response, and risk appetite. The project data supports city and signup-tenure randomization checks, but it does not supply enough information for a comprehensive customer lifetime-value or strategic rollout decision.

## 5. Key Learnings

### What worked well

- User-level experiment metrics correctly included all assigned users, including zero-order users.
- Night economics used the IST [00:00, 04:00) window consistently.
- Delivered-only unit economics were distinguished from cancelled and refunded records.
- Refund negative GMV was preserved and linked rather than subtracted twice.
- Source hashes and report totals supported end-to-end reconciliation.
- The dashboard data package reused existing validated grains instead of recreating business metrics from assumptions.

### What required correction

- Ambiguous metrics needed separate labels and denominators.
- Shared zero-order overhead required explicit separation from order-attributed arm and order-level contribution margin.
- Refund-event timestamps could not replace the original placed-order timestamp for since-launch/refund attribution.
- SQL alias and grouping behavior needed execution and correction.
- Formatting and rounding needed to preserve source precision while presenting concise numbers.

### Responsible AI use in analytics

Responsible analytics use should:

1. Use the source report definition as the authority.
2. Preserve source datasets and clearly label newly generated outputs.
3. Separate identical events, duplicate IDs, refunds, test rows, and cancellations.
4. Use the correct observational unit for inference.
5. Preserve zero denominators and show missing or undefined metrics explicitly.
6. Reconcile calculations through hashes, row counts, SQL/Python checks, and existing reports.
7. Keep fixed and shared costs separate where they cannot be allocated without a stated rule.
8. Present uncertainty and unsupported assumptions rather than claiming certainty.
9. Treat AI output as a reproducible analytical aid, not as the final decision authority.

## Final Judgment

AI was effective at preparing repeatable cleaning, feature, economics, experiment, dashboard, and decision artifacts. The project also showed why human oversight remains necessary: not every numerical discrepancy is a data error, and not every statistically or structurally measured effect is a commercially sufficient reason to act.

The verified evidence supported a cautious conclusion: do not continue blanket free delivery under the observed economics. The final decision should remain conditional on a future margin guardrail, targeted pilot design, and longer-term retention evidence that was not available in the provided project outputs.
