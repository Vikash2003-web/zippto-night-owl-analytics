# Power BI Data Dictionary

## Purpose

This folder contains validated, dashboard-facing tables derived only from the existing Zippto Night Owl reports and processed datasets. It does not create new business values. Metrics are copied or aggregated from validated sources using the original IST, delivered-order, night-window, unit-economics, and experiment definitions.

Folder: `data/processed/dashboard_data/`

## Core definitions

- **IST launch cutoff:** 2026-09-28 00:00:00+05:30.
- **Night:** `hour_band = Night` for `created_at` hour 00–03 IST.
- **Day:** every other hour, including exactly 04:00 IST.
- **Delivered order:** `status = DELIVERED`.
- **Net revenue:** `0.22 × (GMV − discount) + delivery_fee`, rounded to two decimals.
- **Zero-order store-night overhead:** ₹2,300 for an enabled store-night with no delivered night order. It is not assigned to an order or fabricated hour.
- **Experiment denominator:** all assigned users. Zero-order users remain in the denominator and user-level metrics.

## Files

### 1. `executive_overview_kpis.csv`

Grain: one row per executive KPI.

| Column | Power BI data type | Description |
|---|---|---|
| `kpi_name` | Text | KPI label sourced from an existing report |
| `kpi_value` | Decimal number | Reported numerical value; no new calculation |
| `unit` | Text | Unit of measure or rate |
| `scope` | Text | Launch/week/date scope |
| `source_report` | Text | Existing report or report definition used |

Source: `business_questions_report.json`, `unit_economics_report.json`, `experiment_analysis_report.json`.

### 2. `executive_city_performance.csv`

Grain: one row per city.

| Column | Power BI data type | Description |
|---|---|---|
| `rank` | Whole number | Net-GMV rank since launch |
| `city` | Text | Standardized city |
| `delivered_gmv_inr` | Fixed decimal | Delivered GMV since launch |
| `refund_gmv_inr` | Fixed decimal | Negative refunded GMV attributed to the parent delivered order |
| `net_gmv_inr` | Fixed decimal | Delivered GMV plus negative refund GMV; not double-subtracted |
| `delivered_orders` | Whole number | Delivered orders since launch |
| `net_revenue_inr` | Fixed decimal | Delivered-order net revenue |
| `rider_cost_inr` | Fixed decimal | Rider cost |
| `packaging_cost_inr` | Fixed decimal | Packaging cost |
| `night_store_cost_allocated_inr` | Fixed decimal | Night-store cost allocated to delivered orders |
| `unallocated_zero_order_night_cost_inr` | Fixed decimal | Zero-order store-night overhead |
| `total_night_store_cost_inr` | Fixed decimal | Allocated plus unallocated night-store cost |
| `contribution_margin_inr` | Fixed decimal | Net revenue less rider, packaging and total night-store cost |
| `contribution_margin_per_order_inr` | Fixed decimal | City contribution margin divided by delivered orders |

### 3. `night_economics_summary.csv`

Grain: one row per `Night` or `Day` hour band.

| Column | Power BI data type | Description |
|---|---|---|
| `hour_band` | Text | `Night` or `Day` |
| `delivered_orders` | Whole number | Delivered orders since launch |
| `net_revenue_inr` | Fixed decimal | Net revenue |
| `rider_cost_inr` | Fixed decimal | Rider cost |
| `packaging_cost_inr` | Fixed decimal | Packaging cost |
| `night_store_cost_allocated_inr` | Fixed decimal | Cost allocated to delivered night orders |
| `unallocated_zero_order_night_cost_inr` | Fixed decimal | Shared zero-order store-night overhead |
| `total_night_store_cost_inr` | Fixed decimal | Allocated plus unallocated cost |
| `contribution_margin_inr` | Fixed decimal | Net revenue less all costs |
| `contribution_margin_per_order_inr` | Fixed decimal | Band contribution margin divided by delivered orders |

Source: existing `unit_economics_report.json`.

### 4. `night_economics_city.csv`

Grain: one row per city.

Columns are copied from `unit_economics_by_city.csv`: `city`, `night_enabled`, `delivered_orders`, `net_revenue_inr`, `rider_cost_inr`, `packaging_cost_inr`, `night_store_cost_allocated_inr`, `unallocated_zero_order_night_cost_inr`, `total_night_store_cost_inr`, `contribution_margin_inr`, `contribution_margin_per_order_inr`, `eligible_store_nights`, and `zero_order_store_nights`. Types are text or fixed-decimal/whole-number fields as shown in the column names.

### 5. `night_economics_hour.csv`

Grain: one row per hour or one explicit zero-order-night-overhead row.

| Column | Power BI data type | Description |
|---|---|---|
| `row_type` | Text | `HOUR` or `ZERO_ORDER_NIGHT_OVERHEAD` |
| `order_hour` | Decimal number | IST hour; blank for the overhead row |
| `hour_band` | Text | `Night` or `Day` |
| `delivered_orders` | Whole number | Delivered orders at that hour |
| `net_revenue_inr` | Fixed decimal | Net revenue |
| `rider_cost_inr` | Fixed decimal | Rider cost |
| `packaging_cost_inr` | Fixed decimal | Packaging cost |
| `night_store_cost_allocated_inr` | Fixed decimal | Allocated store-night cost |
| `unallocated_zero_order_night_cost_inr` | Fixed decimal | Separate zero-order overhead |
| `total_night_store_cost_inr` | Fixed decimal | Night-store cost total |
| `contribution_margin_inr` | Fixed decimal | Hour/overhead contribution margin |
| `contribution_margin_per_order_inr` | Fixed decimal | Hour contribution margin per delivered order |

Source: existing `unit_economics_by_hour.csv`.

### 6. `night_economics_store.csv`

Grain: one row per store.

Columns are copied from `unit_economics_by_store.csv`: `store_id`, `city`, `night_enabled`, `delivered_orders`, `net_revenue_inr`, `rider_cost_inr`, `packaging_cost_inr`, `night_store_cost_allocated_inr`, `unallocated_zero_order_night_cost_inr`, `total_night_store_cost_inr`, `contribution_margin_inr`, `contribution_margin_per_order_inr`, `eligible_store_nights`, and `zero_order_store_nights`. Power BI types: text/Boolean/whole-number/fixed-decimal.

### 7. `store_night_allocation.csv`

Grain: one row per night-enabled store-night.

| Column | Power BI data type | Description |
|---|---|---|
| `store_id` | Text | Store identifier |
| `night_date_ist` | Date | Calendar night date in IST |
| `city` | Text | Store city |
| `delivered_night_orders` | Whole number | Delivered 00:00–04:00 orders for that store-night |
| `night_store_cost_inr` | Fixed decimal | ₹2,300 store-night cost |
| `allocated_to_orders_inr` | Fixed decimal | Cost allocated across delivered orders |
| `unallocated_zero_order_cost_inr` | Fixed decimal | Full store-night cost if no delivered night orders |
| `average_allocation_per_delivered_order_inr` | Fixed decimal | Allocated cost divided by delivered night orders |
| `allocation_method` | Text | Existing paisa/remainder allocation method |

Source: existing `store_night_cost_allocation.csv`.

### 8. `store_night_overhead.csv`

Grain: one row for total overhead plus one row per city.

| Column | Power BI data type | Description |
|---|---|---|
| `record_type` | Text | Total or by-city zero-order overhead |
| `city` | Text | `All` or standardized city |
| `store_id` | Text | `All` for this aggregate table |
| `zero_order_store_nights` | Whole number | Store-nights with zero delivered night orders |
| `zero_order_store_night_cost_inr` | Fixed decimal | Unallocated store-night cost |

This table must be displayed separately from order-attributed night-store cost.

### 9. `experiment_summary.csv`

Grain: one row per experiment group.

| Column | Power BI data type | Description |
|---|---|---|
| `experiment_group` | Text | `control` or `free_delivery` |
| `assigned_users` | Whole number | All assigned users in the group |
| `night_converting_users` | Whole number | Users with at least one delivered night order |
| `night_conversion_rate` | Percentage/decimal | Converting users divided by assigned users |
| `night_orders` | Whole number | Delivered night orders |
| `night_orders_per_assigned_user` | Decimal number | Night orders divided by all assigned users |
| `night_orders_per_converting_user` | Decimal number | Conditional outcome among converting users |
| `night_gmv_inr` | Fixed decimal | Night GMV |
| `night_aov_gmv_inr` | Fixed decimal | Night GMV divided by night orders |
| `night_discount_inr` | Fixed decimal | Discounts on night delivered orders |
| `night_delivery_fee_inr` | Fixed decimal | Delivery fees on night delivered orders |
| `night_net_revenue_inr` | Fixed decimal | Existing net-revenue total |
| `night_contribution_margin_inr` | Fixed decimal | Order-attributed night CM; excludes shared zero-order overhead |
| `night_contribution_margin_per_assigned_user_inr` | Fixed decimal | User-level CM divided by all assigned users |
| `night_contribution_margin_per_order_inr` | Fixed decimal | User-level CM divided by night delivered orders |

### 10. `experiment_weekly.csv`

Grain: one row per since-launch week and experiment summary.

Key columns include `week_since_launch`, `week_start_ist`, `week_end_ist`, `coverage_days`, `partial_week`, control/free-delivery assigned users, converters, conversion rates, night orders, orders per assigned/converting user, GMV, AOV, CM totals and per-user/per-order metrics, and treatment differences/lifts. Source: existing `experiment_weekly_results.csv`.

Power BI types: text/date/Boolean/whole-number/percentage/fixed-decimal.

### 11. `experiment_user_level_metrics.csv`

Grain: one row per assigned user.

| Column | Power BI data type | Description |
|---|---|---|
| `customer_id` | Text | Assigned customer identifier |
| `experiment_group` | Text | `control` or `free_delivery` |
| `assigned_at` | Date | Assignment date |
| `city` | Text | Supplied customer city snapshot |
| `signup_date` | Date | Customer signup date |
| `signup_tenure_days` | Whole number | Days from signup to assignment |
| `night_order_count` | Whole number | Delivered night order count since launch |
| `night_gmv_inr` | Fixed decimal | Delivered night GMV |
| `night_discount_inr` | Fixed decimal | Delivered night discount |
| `night_delivery_fee_inr` | Fixed decimal | Delivered night delivery fee |
| `night_net_revenue_inr` | Fixed decimal | Delivered night net revenue |
| `night_rider_cost_inr` | Fixed decimal | Delivered night rider cost |
| `night_packaging_cost_inr` | Fixed decimal | Delivered night packaging cost |
| `night_store_cost_allocated_inr` | Fixed decimal | Delivered night allocated store cost |
| `night_contribution_margin_inr` | Fixed decimal | Order-attributed CM; zero for assigned users with no night order |
| `night_converted` | Boolean | True if at least one delivered night order |
| `night_aov_gmv_inr` | Fixed decimal | Night GMV divided by night order count; blank for zero-order users |

Source: existing M4 `experiment_user_level_metrics.csv`. This table retains all 42,000 assigned users.

### 12. `delivery_performance.csv`

Grain: one row per since-launch week, city, and IST hour band.

| Column | Power BI data type | Description |
|---|---|---|
| `week_since_launch` | Whole number | Week 1 onward from launch |
| `week_start_ist` | Date | Monday/first partial week-start date |
| `week_end_ist` | Date | Seven-day/week or partial-week end date |
| `city` | Text | Standardized city |
| `hour_band` | Text | `Night` or `Day` |
| `delivered_orders` | Whole number | Delivered orders in the cell |
| `on_time_delivered_orders` | Whole number | Delivered rows with delivered_minutes <= promised_minutes |
| `on_time_percentage` | Percentage/decimal | On-time count divided by delivered count |
| `average_promised_minutes` | Decimal number | Mean promised minutes |
| `average_delivered_minutes` | Decimal number | Mean delivered minutes |
| `gmv_inr` | Fixed decimal | Delivered GMV |
| `average_gmv_inr` | Fixed decimal | GMV divided by delivered orders |
| `net_revenue_inr` | Fixed decimal | Existing feature net-revenue sum |

Source: existing `feature_engineered_orders.csv`; only since-launch delivered orders are used.

### 13. `power_bi_validation.csv`

Grain: one row per M5 validation check.

| Column | Power BI data type | Description |
|---|---|---|
| `check_name` | Text | Validation check |
| `actual_result` | Text | Observed result |
| `status` | Text | `PASS` or `FAIL` |

## Power BI model recommendations

The data should be loaded into one report model with these relationships:

- `night_economics_city[city]` → `executive_city_performance[city]`
- `night_economics_store[city]` → `executive_city_performance[city]`
- `delivery_performance[city]` → `executive_city_performance[city]`
- `experiment_user_level_metrics[experiment_group]` → `experiment_summary[experiment_group]`
- `experiment_weekly` uses `week_since_launch` and contains both group metrics in one row; do not divide by orders.
- `store_night_allocation[city]` → `executive_city_performance[city]`
- `store_night_overhead[city]` → `executive_city_performance[city]`

No relationships should be created from `night_economics_hour` to order-level tables unless a calendar/hour dimension is added intentionally. `store_night_overhead` is a separate KPI table and must not be summed together with `night_store_cost_allocated_inr`.

## Validation summary

- Source file hashes match existing reports.
- `executive_city_performance` reconciles the four-city net-GMV and unit-economics reports.
- Night/Day economics reconcile to existing unit-economics totals.
- 912 store-night allocation rows and 16 separate zero-order store-nights are preserved.
- 42,000 experiment user rows remain, including 33,032 zero-night-order users.
- 173,726 delivered since-launch orders reconcile to 173,726 unique IDs in the delivery-performance source.
- No source or existing report was modified.
