# Zippto Night Owl: Business Questions

## Definitions and method

- **Night:** `[00:00, 04:00)` IST; 04:00 is Day.
- **Since launch:** original order `created_at` on or after 2026-09-28 00:00 IST.
- Delivered-order metrics exclude cancelled and refunded rows. Q2 and Q9 include the linked negative-GMV refund row.
- Each refund ID ends in `-R`; all 10,005 refund rows map one-to-one to an existing delivered parent. Refunds inherit the parent's city, order date/cohort, and night/day band. Thirty-three refunds were recorded after launch for pre-launch parent orders; they are excluded from the since-launch order cohort.
- Query labels below correspond to sections in [business_questions_queries.sql](./business_questions_queries.sql).

## Q1. Cleaned delivered orders, all 16 weeks

**Metric:** Count `DELIVERED` rows in the feature-engineered canonical dataset, without a launch-date restriction.

**Calculation:** See SQL Q1.

**Answer:** **316,981 delivered orders.**

**Interpretation:** This is the cleaned delivered-order count across the full dataset.

## Q2. Net GMV by city since launch

**Metric:** Delivered GMV for since-launch orders plus the negative GMV of their linked refund rows; cancelled orders excluded. Refunds are attributed to the parent's city and placed-order cohort.

**Calculation:** See SQL Q2.

| Rank | City | Delivered GMV | Refund GMV | Net GMV |
|---:|---|---:|---:|---:|
| 1 | Bengaluru | ₹32,768,928.70 | -₹645,156.96 | **₹32,123,771.74** |
| 2 | Mumbai | ₹29,750,190.00 | -₹586,162.51 | **₹29,164,027.49** |
| 3 | Gurugram | ₹17,351,666.92 | -₹334,294.26 | **₹17,017,372.66** |
| 4 | Hyderabad | ₹17,133,019.82 | -₹317,167.30 | **₹16,815,852.52** |

**Total net GMV:** ₹95,121,024.41.

**Interpretation:** Bengaluru ranks first in net GMV. Negative refund values are included once; they are not subtracted a second time.

## Q3. Night share of delivered orders since launch

**Metric:** Night delivered orders / all delivered orders since launch × 100.

**Calculation:** See SQL Q3.

**Answer:** 29,343 / 173,726 = **16.89%**.

**Interpretation:** About one in six delivered orders since launch was placed during the night window.

## Q4. Average order value (GMV), night vs day

**Metric:** Sum of delivered-order GMV / delivered-order count in each band; GMV is before discounts and refunds.

**Calculation:** See SQL Q4.

| Band | GMV | Delivered orders | AOV |
|---|---:|---:|---:|
| Night | ₹13,940,154.26 | 29,343 | **₹475.08** |
| Day | ₹83,063,651.18 | 144,383 | **₹575.30** |

**Interpretation:** Average GMV per delivered order is lower at night.

## Q5. On-time delivery percentage, night vs day

**Metric:** Delivered rows where `delivered_minutes <= promised_minutes` / delivered rows in the band × 100.

**Calculation:** See SQL Q5.

| Band | On-time deliveries | Delivered orders | On-time |
|---|---:|---:|---:|
| Night | 23,566 | 29,343 | **80.31%** |
| Day | 96,136 | 144,383 | **66.58%** |

**Interpretation:** The observed night on-time percentage is higher than the day percentage.

## Q6. Contribution margin per delivered order, night vs day

**Metric:** Total contribution margin / delivered orders in each band. Contribution margin is net revenue less rider cost, ₹7 packaging per delivered order, and night store cost. All eligible store-nights are charged, including zero-order nights; zero-order overhead is included in Night.

**Calculation:** See SQL Q6; independently reconciled to `unit_economics_report.json`.

| Band | Contribution margin | Delivered orders | CM per order |
|---|---:|---:|---:|
| Night | -₹668,313.50 | 29,343 | **-₹22.78** |
| Day | ₹14,030,313.73 | 144,383 | **₹97.17** |

Night includes ₹36,800 of zero-order store-night overhead.

**Interpretation:** Night orders are negative on average after the full night-store cost; day orders are positive.

## Q7. City with the most negative night contribution margin per order

**Metric:** City night contribution margin, including allocated and zero-order store-night costs, divided by that city's night delivered-order count.

**Calculation:** See SQL Q7.

| City | Night delivered orders | Night contribution margin | CM per night order |
|---|---:|---:|---:|
| Hyderabad | 5,061 | -₹273,095.96 | **-₹53.96** |
| Gurugram | 5,239 | -₹274,580.07 | -₹52.41 |
| Mumbai | 8,973 | -₹93,621.68 | -₹10.43 |
| Bengaluru | 10,070 | -₹27,015.79 | -₹2.68 |

**Answer:** **Hyderabad**, at approximately -₹53.96 per night order.

**Interpretation:** Gurugram has a slightly lower total night CM, but Hyderabad has the worst CM per night order after accounting for the order denominator.

## Q8. Night repeat rate

**Metric:** Customers with at least two distinct delivered night order IDs since launch / customers with at least one × 100.

**Calculation:** See SQL Q8.

**Answer:** 7,687 / 8,968 = **85.72%**.

**Interpretation:** Most customers with a night order placed at least one more night order.

## Q9. Refund rate, night vs day

**Metric:** Absolute GMV of linked refund rows / gross GMV of their delivered parent orders in the same since-launch cohort and band × 100. Refunds are attributed to the parent's placed-order band; cancelled orders are excluded.

**Calculation:** See SQL Q9.

| Band | Refunded GMV | Delivered gross GMV | Refund rows | Refund rate |
|---|---:|---:|---:|---:|
| Night | ₹378,998.28 | ₹13,940,154.26 | 1,357 | **2.72%** |
| Day | ₹1,503,782.75 | ₹83,063,651.18 | 4,320 | **1.81%** |

**Interpretation:** The refund-GMV rate is higher for night orders. The negative refund GMV is converted to a positive numerator once; it is not also netted out of the denominator.

## Q10. Duplicate order rows removed

**Metric:** Exact full-row duplicates removed during cleaning, distinct from verified cross-system copies collapsed in canonical reconciliation. Test filtering is not counted as deduplication.

**Calculation:** Python/report calculation: `raw_exact_duplicate_rows + canonicalized_exact_duplicate_rows_removed = 1,133 + 1,015`; add `cross_system_source_rows_collapsed = 1,543` for the end-to-end duplicate-row total.

**Answer:** **2,148 exact duplicate rows** were removed in cleaning. A further **1,543 verified cross-system duplicate rows** were collapsed during canonicalization, so **3,691 duplicate rows were removed or collapsed** across the full pipeline. Separately, 911 test rows were filtered after exact deduplication.

**Interpretation:** The 1,543 cross-system pairs matched across every business field; one logical order was kept with both source systems preserved in `source_systems`.

## Q11. Raw UTC-stamped timestamps

**Metric:** Count raw order records with UTC-stamped timestamps.

**Calculation:** See SQL Q11; cross-checked against the raw timestamp audit in `cleaning_report.json`.

**Answer:** **102,224 rows**, all from `legacy_pos`.

**Interpretation:** The remaining raw rows are the timezone-naive `app` records, supported as IST by source-system evidence.

## Q12. Experiment night orders per assigned user

**Metric:** Delivered night orders since launch / all distinct users assigned to the group, including users with no qualifying order. Lift = (free-delivery rate / control rate - 1) × 100.

**Calculation:** See SQL Q12.

| Group | Night delivered orders | Assigned users | Orders per assigned user |
|---|---:|---:|---:|
| Control | 13,589 | 20,902 | **0.6501** |
| Free delivery | 15,754 | 21,098 | **0.7467** |

**Answer:** **14.85% positive lift** for free delivery versus control.

**Interpretation:** The free-delivery group placed more night orders per assigned user. This is a descriptive lift; no significance test was requested.

## Validation and reconciliation

- All 12 answers use the original definitions in `data/raw/questions.md`; timezone handling and night boundaries use IST.
- Feature-engineered order IDs are unique. Delivered-only metrics exclude cancellations and refunds.
- All 10,005 refund rows map to a distinct delivered parent. The refund cohort uses parent order time because “since launch” is defined by when the order was placed. The unit-economics report's 5,710 refund rows filtered by refund-event timestamp differ from the 5,677 parent orders in the since-launch order cohort: 33 refund events occurred after launch for pre-launch parent orders.
- Q6 reconciles to the unit economics report, including ₹36,800 unallocated zero-order night overhead. City-night costs include all 228 store-nights per city, including ₹9,200 of zero-order cost per city.
- Duplicate counts reconcile to the cleaning and reconciliation reports: 1,133 raw exact duplicates + 1,015 post-standardization exact duplicates + 1,543 canonicalized cross-system copies. Test rows are separate.
- Q11 matches the raw source timestamp audit: 102,224 UTC-stamped rows.
- SHA-256 checks against existing reports confirmed the raw orders, feature data, unit-economics orders, and processed reference inputs were unchanged. Only the three requested report/query files were created.

**Overall validation: PASS.**
