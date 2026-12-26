"""Validate saved Zippto Night Owl datasets and reconcile them to existing reports.

This script is read-only. It validates existing data products; it does not rerun
the missing cleaning, canonicalization, feature-engineering, or cost-allocation ETL.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import zipfile
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"
LAUNCH = "2026-09-28 00:00:00"
TOLERANCE = 0.02


def sql_path(path: Path) -> str:
    """Return a quoted path usable by DuckDB table functions on Windows."""
    value = path.resolve().as_posix().replace("'", "''")
    return f"'{value}'"


def csv_table(path: Path) -> str:
    return f"read_csv_auto({sql_path(path)}, header = true)"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def close(actual: float, expected: float, tolerance: float = TOLERANCE) -> bool:
    return math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=tolerance)


def main() -> int:
    cleaning = json.loads((PROCESSED / "cleaning_report.json").read_text(encoding="utf-8"))
    reconciliation = json.loads(
        (PROCESSED / "order_reconciliation_report.json").read_text(encoding="utf-8")
    )
    feature_report = json.loads(
        (PROCESSED / "feature_engineering_report.json").read_text(encoding="utf-8")
    )
    feature_audit = json.loads(
        (PROCESSED / "feature_engineering_audit.json").read_text(encoding="utf-8")
    )
    unit_report = json.loads(
        (PROCESSED / "unit_economics_report.json").read_text(encoding="utf-8")
    )
    experiment_report = json.loads(
        (PROCESSED / "experiment_analysis_report.json").read_text(encoding="utf-8")
    )
    business_report = json.loads(
        (PROCESSED / "business_questions_report.json").read_text(encoding="utf-8")
    )

    required_paths = [
        RAW / "orders.csv",
        PROCESSED / "orders.csv",
        PROCESSED / "canonical_orders.csv",
        PROCESSED / "feature_engineered_orders.csv",
        PROCESSED / "unit_economics_orders.csv",
        PROCESSED / "store_night_cost_allocation.csv",
        PROCESSED / "experiment_assignment.csv",
        PROCESSED / "experiment_user_level_metrics.csv",
        PROCESSED / "experiment_weekly_results.csv",
        PROCESSED / "business_questions_queries.sql",
        PROCESSED / "dashboard_data" / "power_bi_validation.csv",
        PROCESSED / "dashboard_data" / "Zippto_Night_Owl_Dashboard.pbix",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_paths if not path.is_file()]
    if missing:
        print(json.dumps({"status": "FAIL", "missing_required_files": missing}, indent=2))
        return 1

    results: list[dict[str, object]] = []

    def record(name: str, expected: str, actual: object, passed: bool) -> None:
        results.append(
            {
                "check": name,
                "expected": expected,
                "actual": actual,
                "status": "PASS" if passed else "FAIL",
            }
        )

    for filename, expected_hash in cleaning["source"]["raw_input_sha256"].items():
        source = RAW / filename
        actual_hash = sha256(source) if source.is_file() else None
        record(
            f"Raw source hash: {filename}",
            expected_hash,
            actual_hash,
            actual_hash == expected_hash,
        )

    canonical_path = PROCESSED / "canonical_orders.csv"
    feature_path = PROCESSED / "feature_engineered_orders.csv"
    unit_path = PROCESSED / "unit_economics_orders.csv"
    canonical_hash = sha256(canonical_path)
    feature_hash = sha256(feature_path)
    unit_hash = sha256(unit_path)
    record(
        "Canonical input hash",
        feature_report["input_sha256"],
        canonical_hash,
        canonical_hash == feature_report["input_sha256"],
    )
    record(
        "Feature output hash",
        feature_report["output_sha256"],
        feature_hash,
        feature_hash == feature_report["output_sha256"],
    )
    record(
        "Feature hash used by unit economics",
        unit_report["source_files"]["sha256_before"]["orders"],
        feature_hash,
        feature_hash == unit_report["source_files"]["sha256_before"]["orders"],
    )
    record(
        "Unit-economics order output hash",
        unit_report["output_sha256"]["unit_economics_orders.csv"],
        unit_hash,
        unit_hash == unit_report["output_sha256"]["unit_economics_orders.csv"],
    )

    con = duckdb.connect(database=":memory:")

    def one(sql: str):
        return con.execute(sql).fetchone()

    def all_rows(sql: str):
        cursor = con.execute(sql)
        names = [column[0] for column in cursor.description]
        return names, cursor.fetchall()

    canonical = csv_table(canonical_path)
    features = csv_table(feature_path)
    unit = csv_table(unit_path)
    allocation = csv_table(PROCESSED / "store_night_cost_allocation.csv")

    row_count, unique_ids = one(
        f"SELECT count(*), count(DISTINCT order_id) FROM {canonical}"
    )
    expected_canonical = reconciliation["reconciliation_metrics"]["final_analytical_row_count"]
    record(
        "Canonical rows and unique IDs",
        f"{expected_canonical} rows and unique order_id",
        {"rows": row_count, "unique_order_ids": unique_ids},
        row_count == expected_canonical and unique_ids == row_count,
    )

    feature_rows, feature_ids = one(
        f"SELECT count(*), count(DISTINCT order_id) FROM {features}"
    )
    record(
        "Feature rows and unique IDs",
        f"{feature_report['output_rows']} rows and unique order_id",
        {"rows": feature_rows, "unique_order_ids": feature_ids},
        feature_rows == feature_report["output_rows"] and feature_ids == feature_rows,
    )

    base_columns = reconciliation["outputs"]["canonical_columns"]
    comparisons = " OR ".join(
        f"c.{column} IS DISTINCT FROM f.{column}" for column in base_columns
    )
    original_mismatches = one(
        f"""
        SELECT count(*)
        FROM {canonical} c
        FULL OUTER JOIN {features} f USING (order_id)
        WHERE c.order_id IS NULL OR f.order_id IS NULL OR {comparisons}
        """
    )[0]
    record(
        "Canonical columns preserved in feature data",
        "All canonical rows and original business-column values match by unique order_id",
        {"mismatched_or_missing_rows": original_mismatches},
        original_mismatches == 0,
    )

    status_rows = all_rows(
        f"SELECT status, count(*) AS rows FROM {features} GROUP BY status ORDER BY status"
    )[1]
    status_counts = {status: count for status, count in status_rows}
    expected_statuses = feature_report["status_counts"]
    record(
        "Feature status counts",
        expected_statuses,
        status_counts,
        status_counts == expected_statuses,
    )

    timestamp_checks = one(
        f"""
        WITH parsed AS (
          SELECT *,
            try_cast(created_at AS TIMESTAMPTZ) AS parsed_ts,
            timezone('Asia/Kolkata', try_cast(created_at AS TIMESTAMPTZ)) AS local_ts
          FROM {features}
        )
        SELECT
          count(*) FILTER (WHERE parsed_ts IS NULL),
          count(*) FILTER (WHERE order_date <> strftime(local_ts, '%Y-%m-%d')),
          count(*) FILTER (WHERE order_hour <> extract(hour FROM local_ts)),
          count(*) FILTER (WHERE order_week <> week(local_ts)),
          count(*) FILTER (
            WHERE cast(is_night AS BOOLEAN) IS DISTINCT FROM (extract(hour FROM local_ts) < 4)
          ),
          count(*) FILTER (
            WHERE hour_band IS DISTINCT FROM
              CASE WHEN extract(hour FROM local_ts) < 4 THEN 'Night' ELSE 'Day' END
          ),
          count(*) FILTER (WHERE net_gmv IS DISTINCT FROM gmv),
          count(*) FILTER (
            WHERE abs(
              net_revenue
              - round_even((0.22 * (gmv - discount) + delivery_fee) * 100, 0) / 100.0
            ) > 0.000001
          ),
          count(*) FILTER (
            WHERE status = 'DELIVERED'
              AND cast(is_on_time AS BOOLEAN) IS DISTINCT FROM
                  (delivered_minutes <= promised_minutes)
          ),
          count(*) FILTER (
            WHERE status <> 'DELIVERED' AND is_on_time IS NOT NULL
          )
        FROM parsed
        """
    )
    timestamp_suffix_missing = one(
        f"""
        SELECT count(*)
        FROM read_csv({sql_path(feature_path)}, header = true, all_varchar = true)
        WHERE NOT ends_with(created_at, '+05:30')
        """
    )[0]
    labels = [
        "missing +05:30 suffix",
        "timestamp parse failures",
        "order_date mismatches",
        "order_hour mismatches",
        "ISO week mismatches",
        "is_night mismatches",
        "hour_band mismatches",
        "net_gmv mismatches",
        "net_revenue mismatches",
        "delivered is_on_time mismatches",
        "non-delivered non-null is_on_time",
    ]
    time_actual = dict(zip(labels, (timestamp_suffix_missing, *timestamp_checks)))
    record(
        "Feature engineering calculations",
        "Every timestamp, IST-derived feature, net GMV, revenue, and on-time flag validates",
        time_actual,
        all(value == 0 for value in timestamp_checks),
    )

    non_delivered_statuses = one(
        f"""
        SELECT count(*) FILTER (WHERE status = 'REFUNDED'),
               count(*) FILTER (WHERE status = 'CANCELLED'),
               count(*) FILTER (WHERE status = 'DELIVERED' AND is_test)
        FROM {features}
        """
    )
    record(
        "Refund, cancellation, and test retention",
        "Refund and cancelled rows remain identifiable; no test orders remain",
        {
            "refund_rows": non_delivered_statuses[0],
            "cancelled_rows": non_delivered_statuses[1],
            "test_delivered_rows": non_delivered_statuses[2],
        },
        non_delivered_statuses[0] == expected_statuses["REFUNDED"]
        and non_delivered_statuses[1] == expected_statuses["CANCELLED"]
        and non_delivered_statuses[2] == 0,
    )

    delivered_count, delivered_unique = one(
        f"SELECT count(*), count(DISTINCT order_id) FROM {unit}"
    )
    expected_delivered = unit_report["metrics"]["delivered_orders_used"]
    record(
        "Unit-economics delivered orders",
        f"{expected_delivered} unique delivered orders",
        {"rows": delivered_count, "unique_order_ids": delivered_unique},
        delivered_count == expected_delivered and delivered_unique == delivered_count,
    )

    unit_totals = one(
        f"""
        SELECT sum(net_revenue), sum(rider_cost_inr), sum(packaging_cost_inr),
               sum(night_store_cost_allocated_inr),
               sum(contribution_margin_before_unallocated_store_night_cost_inr)
        FROM {unit}
        """
    )
    unallocated, store_nights, zero_nights, total_store_cost = one(
        f"""
        SELECT sum(unallocated_zero_order_cost_inr), count(*),
               count(*) FILTER (WHERE delivered_night_orders = 0),
               sum(night_store_cost_inr)
        FROM {allocation}
        """
    )
    metrics = unit_report["metrics"]
    economics_ok = (
        close(unit_totals[0], metrics["total_net_revenue_inr"])
        and close(unit_totals[1], metrics["total_rider_cost_inr"])
        and close(unit_totals[2], metrics["total_packaging_cost_inr"])
        and close(unit_totals[3], metrics["night_store_cost_allocated_to_delivered_orders_inr"])
        and close(unit_totals[4] - unallocated, metrics["total_contribution_margin_inr"])
        and close(unallocated, metrics["zero_order_night_store_cost_unallocated_inr"])
        and close(total_store_cost, metrics["total_night_store_cost_inr"])
        and store_nights == metrics["eligible_store_nights"]
        and zero_nights == metrics["zero_delivered_order_store_nights"]
    )
    record(
        "Unit-economics total reconciliation",
        "Order totals plus separately recorded zero-order overhead equal validated report totals",
        {
            "net_revenue": unit_totals[0],
            "rider_cost": unit_totals[1],
            "packaging_cost": unit_totals[2],
            "allocated_store_cost": unit_totals[3],
            "unallocated_zero_order_cost": unallocated,
            "store_nights": store_nights,
            "zero_order_store_nights": zero_nights,
        },
        economics_ok,
    )

    band_rows = all_rows(
        f"""
        SELECT hour_band, count(*) AS orders, sum(net_revenue) AS revenue,
               sum(rider_cost_inr) AS rider, sum(packaging_cost_inr) AS packaging,
               sum(night_store_cost_allocated_inr) AS allocated,
               sum(contribution_margin_before_unallocated_store_night_cost_inr) AS cm
        FROM {unit}
        GROUP BY hour_band
        """
    )[1]
    band_values = {row[0]: row[1:] for row in band_rows}
    band_expected = {
        row["hour_band"]: row for row in unit_report["night_day_comparison"]
    }
    bands_match = all(
        band in band_values
        and band_values[band][0] == expected["delivered_orders"]
        and close(band_values[band][1], expected["net_revenue_inr"])
        and close(band_values[band][2], expected["rider_cost_inr"])
        and close(band_values[band][3], expected["packaging_cost_inr"])
        and close(band_values[band][4], expected["night_store_cost_allocated_inr"])
        and close(
            band_values[band][5]
            - (unallocated if band == "Night" else 0),
            expected["contribution_margin_inr"],
        )
        for band, expected in band_expected.items()
    )
    record(
        "Night/Day unit-economics reconciliation",
        "Order aggregates and zero-order overhead match report by hour_band",
        {
            band: {
                "orders": values[0],
                "contribution_margin_after_unallocated": values[5]
                - (unallocated if band == "Night" else 0),
            }
            for band, values in band_values.items()
        },
        bands_match,
    )

    user_metrics = csv_table(PROCESSED / "experiment_user_level_metrics.csv")
    assignments = csv_table(PROCESSED / "experiment_assignment.csv")
    user_count, unique_users, assignment_missing = one(
        f"""
        SELECT (SELECT count(*) FROM {user_metrics}),
               (SELECT count(DISTINCT customer_id) FROM {user_metrics}),
               (SELECT count(*) FROM {assignments} a
                LEFT JOIN {user_metrics} u USING (customer_id)
                WHERE u.customer_id IS NULL)
        """
    )
    expected_assigned = experiment_report["randomization_check"]["assigned_users"]
    record(
        "Experiment user-level population",
        f"{expected_assigned} unique user rows, including zero-order users, matching assignments",
        {
            "user_metric_rows": user_count,
            "unique_users": unique_users,
            "assignments_without_user_metric": assignment_missing,
        },
        user_count == expected_assigned
        and unique_users == user_count
        and assignment_missing == 0,
    )

    experiment_group_rows = all_rows(
        f"""
        SELECT experiment_group, count(*) AS assigned_users,
               sum(CASE WHEN night_converted THEN 1 ELSE 0 END) AS converters,
               sum(night_order_count) AS night_orders,
               avg(night_order_count) AS orders_per_user,
               sum(night_gmv_inr) AS gmv,
               sum(night_contribution_margin_inr) AS cm
        FROM {user_metrics}
        GROUP BY experiment_group
        """
    )[1]
    group_values = {row[0]: row[1:] for row in experiment_group_rows}
    group_expected = experiment_report["outcomes"]["groups"]
    experiment_match = True
    for group in ("control", "free_delivery"):
        values = group_values.get(group)
        expected = group_expected[group]
        experiment_match = experiment_match and values is not None
        if values is not None:
            experiment_match = experiment_match and (
                values[0] == expected["assigned_users"]
                and values[1] == expected["night_converting_users"]
                and values[2] == expected["night_orders"]
                and close(values[3], expected["night_orders_per_assigned_user"], 1e-9)
                and close(values[4], expected["night_gmv_inr"], TOLERANCE)
                and close(
                    values[5],
                    expected["order_attributed_contribution_margin_inr"],
                    TOLERANCE,
                )
            )
    record(
        "Experiment descriptive outcome reconciliation",
        "Assigned users, conversion, order frequency, GMV, and order-attributed CM match M4 report",
        {
            group: {
                "assigned_users": values[0],
                "converters": values[1],
                "night_orders": values[2],
                "orders_per_assigned_user": values[3],
                "gmv": values[4],
                "order_attributed_cm": values[5],
            }
            for group, values in group_values.items()
        },
        experiment_match,
    )

    dashboard_validation = csv_table(
        PROCESSED / "dashboard_data" / "power_bi_validation.csv"
    )
    failed_dashboard_checks = one(
        f"SELECT count(*) FROM {dashboard_validation} WHERE status <> 'PASS'"
    )[0]
    record(
        "Power BI dataset validation report",
        "All recorded dashboard validations pass",
        {"failed_checks": failed_dashboard_checks},
        failed_dashboard_checks == 0,
    )

    pbix = PROCESSED / "dashboard_data" / "Zippto_Night_Owl_Dashboard.pbix"
    try:
        with zipfile.ZipFile(pbix) as package:
            page_count = sum(
                name.startswith("Report/definition/pages/")
                and name.endswith("/page.json")
                for name in package.namelist()
            )
        pbix_valid = page_count == 4
    except zipfile.BadZipFile:
        page_count = 0
        pbix_valid = False
    record(
        "PBIX package structure",
        "Saved PBIX is a readable ZIP package with four report pages",
        {"page_count": page_count},
        pbix_valid,
    )

    limitations = [
        "Cleaning and canonicalization are not regenerated: the original ETL source code is absent. Existing outputs are checked against saved hashes and reports.",
        "Feature engineering is validated row-by-row against canonical inputs, but the original feature dataset is not rewritten.",
        "Unit economics are reconciled from saved order-level costs and allocations. The original cost allocation build script is unavailable and is not rerun.",
        "Experiment descriptive user-level totals are reconciled. The M4 bootstrap intervals and clustered weekly trend inference are not recalculated by this pipeline.",
        "Power BI refresh/rendering requires Power BI Desktop and is not executed by these Python scripts.",
    ]
    failed_count = sum(result["status"] == "FAIL" for result in results)
    output = {
        "status": "PASS" if failed_count == 0 else "FAIL",
        "project_root": str(ROOT),
        "checks_passed": len(results) - failed_count,
        "checks_failed": failed_count,
        "checks": results,
        "reproducibility_limitations": limitations,
        "read_only": True,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))
    con.close()
    return 0 if failed_count == 0 else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"Pipeline validation failed: {type(error).__name__}: {error}", file=sys.stderr)
        raise
