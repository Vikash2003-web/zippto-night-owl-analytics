-- DuckDB SQL. Run from the project root.
-- Source: data/raw/questions.md. Dates and order bands are evaluated in IST.
-- Q2/Q9 assign each REFUNDED row to its delivered parent order by stripping -R.

-- Q1: Delivered orders across all 16 weeks.
SELECT COUNT(*) AS delivered_orders
FROM read_csv_auto('data/processed/feature_engineered_orders.csv', header = true)
WHERE status = 'DELIVERED';

-- Q2: Net GMV by city since launch; parent placed date determines cohort/city.
WITH f AS (
    SELECT *, CAST(created_at AS TIMESTAMPTZ) AS order_ts
    FROM read_csv_auto('data/processed/feature_engineered_orders.csv', header = true)
),
delivered AS (
    SELECT order_id, city, CAST(gmv AS DOUBLE) AS gmv,
           timezone('Asia/Kolkata', order_ts) AS local_ts
    FROM f WHERE status = 'DELIVERED'
),
cohort_parents AS (
    SELECT * FROM delivered
    WHERE local_ts >= TIMESTAMP '2026-09-28 00:00:00'
),
net_rows AS (
    SELECT city, gmv FROM cohort_parents
    UNION ALL
    SELECT p.city, CAST(r.gmv AS DOUBLE) AS gmv
    FROM f r
    JOIN delivered p
      ON p.order_id = regexp_replace(r.order_id, '-R$', '')
    WHERE r.status = 'REFUNDED'
      AND p.local_ts >= TIMESTAMP '2026-09-28 00:00:00'
)
SELECT city, SUM(gmv) AS net_gmv_inr
FROM net_rows
GROUP BY city
ORDER BY net_gmv_inr DESC;

-- Q3: Night delivered orders as a share of all delivered orders since launch.
WITH d AS (
    SELECT timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ)) AS local_ts
    FROM read_csv_auto('data/processed/feature_engineered_orders.csv', header = true)
    WHERE status = 'DELIVERED'
),
c AS (
    SELECT COUNT(*) AS delivered_orders,
           SUM(CASE WHEN EXTRACT(HOUR FROM local_ts) < 4 THEN 1 ELSE 0 END) AS night_orders
    FROM d
    WHERE local_ts >= TIMESTAMP '2026-09-28 00:00:00'
)
SELECT night_orders, delivered_orders,
       100.0 * night_orders / delivered_orders AS night_share_percent
FROM c;

-- Q4: Delivered GMV AOV by band since launch.
WITH d AS (
    SELECT CAST(gmv AS DOUBLE) AS gmv,
           EXTRACT(HOUR FROM timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ))) AS hour_ist
    FROM read_csv_auto('data/processed/feature_engineered_orders.csv', header = true)
    WHERE status = 'DELIVERED'
      AND timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ))
          >= TIMESTAMP '2026-09-28 00:00:00'
)
SELECT CASE WHEN hour_ist < 4 THEN 'Night' ELSE 'Day' END AS hour_band,
       COUNT(*) AS delivered_orders,
       SUM(gmv) AS gmv_inr,
       AVG(gmv) AS aov_inr
FROM d
GROUP BY hour_band
ORDER BY hour_band;

-- Q5: Delivered within promised minutes by band since launch.
WITH d AS (
    SELECT CAST(delivered_minutes AS DOUBLE) <= CAST(promised_minutes AS DOUBLE) AS on_time,
           EXTRACT(HOUR FROM timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ))) AS hour_ist
    FROM read_csv_auto('data/processed/feature_engineered_orders.csv', header = true)
    WHERE status = 'DELIVERED'
      AND timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ))
          >= TIMESTAMP '2026-09-28 00:00:00'
)
SELECT CASE WHEN hour_ist < 4 THEN 'Night' ELSE 'Day' END AS hour_band,
       COUNT(*) AS delivered_orders,
       SUM(CASE WHEN on_time THEN 1 ELSE 0 END) AS on_time_orders,
       100.0 * SUM(CASE WHEN on_time THEN 1 ELSE 0 END) / COUNT(*) AS on_time_percent
FROM d
GROUP BY hour_band
ORDER BY hour_band;

-- Q6: Contribution margin per delivered order. Add all zero-order store-night
-- overhead to Night; the order-level CM field already includes allocated cost.
WITH ue AS (
    SELECT *,
           timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ)) AS local_ts
    FROM read_csv_auto('data/processed/unit_economics_orders.csv', header = true)
),
overhead AS (
    SELECT SUM(CAST(unallocated_zero_order_cost_inr AS DOUBLE)) AS amount
    FROM read_csv_auto('data/processed/store_night_cost_allocation.csv', header = true)
),
band_totals AS (
    SELECT CASE WHEN EXTRACT(HOUR FROM local_ts) < 4 THEN 'Night' ELSE 'Day' END AS hour_band,
           COUNT(*) AS delivered_orders,
           SUM(CAST(contribution_margin_before_unallocated_store_night_cost_inr AS DOUBLE)) AS cm_before_unallocated
    FROM ue
    WHERE status = 'DELIVERED'
      AND local_ts >= TIMESTAMP '2026-09-28 00:00:00'
    GROUP BY CASE WHEN EXTRACT(HOUR FROM local_ts) < 4 THEN 'Night' ELSE 'Day' END
)
SELECT b.hour_band, b.delivered_orders,
       b.cm_before_unallocated -
           CASE WHEN b.hour_band = 'Night' THEN COALESCE(o.amount, 0) ELSE 0 END AS contribution_margin_inr,
       (b.cm_before_unallocated -
           CASE WHEN b.hour_band = 'Night' THEN COALESCE(o.amount, 0) ELSE 0 END)
           / b.delivered_orders AS contribution_margin_per_order_inr
FROM band_totals b
CROSS JOIN overhead o
ORDER BY b.hour_band;

-- Q7: City night CM/order, including each city's zero-order store-night cost.
WITH ue AS (
    SELECT *,
           timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ)) AS local_ts
    FROM read_csv_auto('data/processed/unit_economics_orders.csv', header = true)
),
night_orders AS (
    SELECT city, COUNT(*) AS night_orders,
           SUM(CAST(contribution_margin_before_unallocated_store_night_cost_inr AS DOUBLE)) AS cm_before_unallocated
    FROM ue
    WHERE status = 'DELIVERED'
      AND local_ts >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM local_ts) < 4
    GROUP BY city
),
city_overhead AS (
    SELECT city, SUM(CAST(unallocated_zero_order_cost_inr AS DOUBLE)) AS zero_order_cost
    FROM read_csv_auto('data/processed/store_night_cost_allocation.csv', header = true)
    GROUP BY city
)
SELECT n.city, n.night_orders,
       n.cm_before_unallocated - COALESCE(o.zero_order_cost, 0) AS night_contribution_margin_inr,
       (n.cm_before_unallocated - COALESCE(o.zero_order_cost, 0)) / n.night_orders
           AS contribution_margin_per_night_order_inr
FROM night_orders n
LEFT JOIN city_overhead o USING (city)
ORDER BY contribution_margin_per_night_order_inr ASC;

-- Q8: Customers with at least 2 night orders / customers with at least 1.
WITH customer_nights AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS night_orders
    FROM read_csv_auto('data/processed/feature_engineered_orders.csv', header = true)
    WHERE status = 'DELIVERED'
      AND timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ))
          >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ))) < 4
    GROUP BY customer_id
)
SELECT COUNT(*) AS customers_with_night_order,
       SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
       100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*) AS repeat_rate_percent
FROM customer_nights;

-- Q9: Refund GMV / parent delivered gross GMV by the original order's band.
WITH f AS (
    SELECT *, CAST(created_at AS TIMESTAMPTZ) AS order_ts
    FROM read_csv_auto('data/processed/feature_engineered_orders.csv', header = true)
),
parents AS (
    SELECT order_id, CAST(gmv AS DOUBLE) AS delivered_gmv,
           timezone('Asia/Kolkata', order_ts) AS local_ts,
           CASE WHEN EXTRACT(HOUR FROM timezone('Asia/Kolkata', order_ts)) < 4
                THEN 'Night' ELSE 'Day' END AS hour_band
    FROM f WHERE status = 'DELIVERED'
),
cohort_parents AS (
    SELECT * FROM parents WHERE local_ts >= TIMESTAMP '2026-09-28 00:00:00'
),
refund_totals AS (
    SELECT p.hour_band, SUM(-CAST(r.gmv AS DOUBLE)) AS refunded_gmv,
           COUNT(*) AS refund_rows
    FROM f r
    JOIN cohort_parents p
      ON p.order_id = regexp_replace(r.order_id, '-R$', '')
    WHERE r.status = 'REFUNDED'
    GROUP BY p.hour_band
),
gmv_totals AS (
    SELECT hour_band, SUM(delivered_gmv) AS delivered_gmv
    FROM cohort_parents
    GROUP BY hour_band
)
SELECT g.hour_band, r.refunded_gmv, g.delivered_gmv, r.refund_rows,
       100.0 * r.refunded_gmv / g.delivered_gmv AS refund_rate_percent
FROM gmv_totals g
JOIN refund_totals r USING (hour_band)
ORDER BY g.hour_band;

-- Q10: Exact duplicate counts are recorded by the cleaning/reconciliation
-- audits because the post-standardization equality test is an ETL operation.
-- Python/report calculation:
-- clean = json.load(open('data/processed/cleaning_report.json'))
-- recon = json.load(open('data/processed/order_reconciliation_report.json'))
-- exact_removed = (clean['duplicate_audit']['raw_exact_duplicate_rows']
--     + clean['duplicate_audit']['canonicalized_exact_duplicate_rows_removed'])
-- cross_system_collapsed = recon['reconciliation_metrics']['cross_system_source_rows_collapsed']
-- Result: exact_removed=2148; cross_system_collapsed=1543; total=3691.
-- The 911 test rows removed after exact deduplication are not duplicate rows.

-- Q11: Raw UTC-stamped timestamps.
SELECT COUNT(*) AS raw_utc_stamped_rows
FROM read_csv('data/raw/orders.csv', header = true, all_varchar = true)
WHERE source_system = 'legacy_pos'
  AND regexp_matches(created_at, 'Z$');

-- Q12: Night delivered orders per all assigned users; include zero-order users.
WITH assignments AS (
    SELECT customer_id, experiment_group
    FROM read_csv_auto('data/processed/experiment_assignment.csv', header = true)
),
night_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM read_csv_auto('data/processed/feature_engineered_orders.csv', header = true)
    WHERE status = 'DELIVERED'
      AND timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ))
          >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ))) < 4
    GROUP BY customer_id
),
group_results AS (
    SELECT a.experiment_group,
           COUNT(DISTINCT a.customer_id) AS assigned_users,
           SUM(COALESCE(n.night_orders, 0)) AS night_orders
    FROM assignments a
    LEFT JOIN night_orders n USING (customer_id)
    GROUP BY a.experiment_group
),
rates AS (
    SELECT *,
           CAST(night_orders AS DOUBLE) / assigned_users AS orders_per_assigned_user
    FROM group_results
)
SELECT experiment_group, night_orders, assigned_users, orders_per_assigned_user,
       100.0 * (
           MAX(CASE WHEN experiment_group = 'free_delivery' THEN orders_per_assigned_user END)
               OVER ()
           / MAX(CASE WHEN experiment_group = 'control' THEN orders_per_assigned_user END)
               OVER () - 1
       ) AS free_delivery_lift_percent
FROM rates
ORDER BY experiment_group;
