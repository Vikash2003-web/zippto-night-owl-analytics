"""Execute the saved DuckDB queries for the 12 business questions.

Q10 is reconstructed from the saved cleaning/reconciliation audit counts because
the original ETL code that removed duplicates is not present in the project.
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
SQL_PATH = PROCESSED / "business_questions_queries.sql"


def close(actual: float, expected: float, tolerance: float = 0.02) -> bool:
    return math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=tolerance)


def query_sections(sql_text: str) -> dict[int, str]:
    markers = list(re.finditer(r"^-- Q(\d+):.*$", sql_text, re.MULTILINE))
    sections: dict[int, str] = {}
    for index, marker in enumerate(markers):
        end = markers[index + 1].start() if index + 1 < len(markers) else len(sql_text)
        body = sql_text[marker.end() : end]
        executable = "\n".join(
            line for line in body.splitlines() if not line.lstrip().startswith("--")
        ).strip()
        sections[int(marker.group(1))] = executable
    return sections


def rows_as_dicts(cursor) -> list[dict[str, object]]:
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def compare_rows(question_id: int, rows: list[dict], report: dict) -> bool:
    result = report["result"]
    if question_id == 1:
        return int(rows[0]["delivered_orders"]) == result["delivered_orders"]
    if question_id == 2:
        expected = result["cities_ranked"]
        return len(rows) == len(expected) and all(
            actual["city"] == wanted["city"]
            and close(actual["net_gmv_inr"], wanted["net_gmv"])
            for actual, wanted in zip(rows, expected)
        )
    if question_id == 3:
        row = rows[0]
        return (
            int(row["night_orders"]) == result["night_delivered_orders"]
            and int(row["delivered_orders"]) == result["all_delivered_orders"]
            and close(row["night_share_percent"], result["share_percent"], 1e-7)
        )
    if question_id in (4, 5, 6):
        expected = result["night_day"] if "night_day" in result else None
        band_result = {"night": result["night"], "day": result["day"]}
        if question_id == 6:
            band_result = {
                band.lower(): {
                    "delivered_orders": result[band.lower()]["delivered_orders"],
                    "contribution_margin": result[band.lower()]["contribution_margin"],
                    "contribution_margin_per_order": result[band.lower()][
                        "contribution_margin_per_order"
                    ],
                }
                for band in ("Night", "Day")
            }
        if question_id == 4:
            return len(rows) == 2 and all(
                int(row["delivered_orders"]) == band_result[row["hour_band"].lower()]["orders"]
                and close(row["gmv_inr"], band_result[row["hour_band"].lower()]["gmv"])
                and close(row["aov_inr"], band_result[row["hour_band"].lower()]["aov"], 1e-7)
                for row in rows
            )
        if question_id == 5:
            return len(rows) == 2 and all(
                int(row["delivered_orders"])
                == band_result[row["hour_band"].lower()]["delivered_orders"]
                and int(row["on_time_orders"])
                == band_result[row["hour_band"].lower()]["on_time_orders"]
                and close(
                    row["on_time_percent"],
                    band_result[row["hour_band"].lower()]["on_time_percent"],
                    1e-7,
                )
                for row in rows
            )
        return len(rows) == 2 and all(
            int(row["delivered_orders"])
            == band_result[row["hour_band"].lower()]["delivered_orders"]
            and close(
                row["contribution_margin_inr"],
                band_result[row["hour_band"].lower()]["contribution_margin"],
            )
            and close(
                row["contribution_margin_per_order_inr"],
                band_result[row["hour_band"].lower()]["contribution_margin_per_order"],
                0.01,
            )
            for row in rows
        )
    if question_id == 7:
        expected = result["city_ranking_most_negative_first"]
        return len(rows) == len(expected) and all(
            actual["city"] == wanted["city"]
            and int(actual["night_orders"]) == wanted["night_orders"]
            and close(
                actual["contribution_margin_per_night_order_inr"],
                wanted["contribution_margin_per_night_order"],
                1e-7,
            )
            for actual, wanted in zip(rows, expected)
        )
    if question_id == 8:
        row = rows[0]
        return (
            int(row["customers_with_night_order"])
            == result["customers_with_at_least_one_night_order"]
            and int(row["repeat_customers"])
            == result["customers_with_two_or_more_night_orders"]
            and close(row["repeat_rate_percent"], result["repeat_rate_percent"], 1e-7)
        )
    if question_id == 9:
        return len(rows) == 2 and all(
            int(row["refund_rows"])
            == result[row["hour_band"].lower()]["refund_rows"]
            and close(
                row["refunded_gmv"],
                result[row["hour_band"].lower()]["refunded_gmv"],
            )
            and close(
                row["delivered_gmv"],
                result[row["hour_band"].lower()]["delivered_gmv"],
            )
            and close(
                row["refund_rate_percent"],
                result[row["hour_band"].lower()]["refund_rate_percent"],
                1e-7,
            )
            for row in rows
        )
    if question_id == 11:
        return int(rows[0]["raw_utc_stamped_rows"]) == result["raw_utc_stamped_rows"]
    if question_id == 12:
        expected = result
        return len(rows) == 2 and all(
            int(row["night_orders"])
            == expected[row["experiment_group"]]["night_orders"]
            and int(row["assigned_users"])
            == expected[row["experiment_group"]]["assigned_users"]
            and close(
                row["orders_per_assigned_user"],
                expected[row["experiment_group"]]["night_orders_per_assigned_user"],
                1e-7,
            )
            and close(
                row["free_delivery_lift_percent"],
                expected["percentage_lift_free_delivery_vs_control"],
                1e-7,
            )
            for row in rows
        )
    raise ValueError(f"No report reconciliation implemented for Q{question_id}.")


def main() -> int:
    if not SQL_PATH.is_file():
        raise FileNotFoundError(SQL_PATH)
    saved_report = json.loads(
        (PROCESSED / "business_questions_report.json").read_text(encoding="utf-8")
    )
    cleaning_report = json.loads(
        (PROCESSED / "cleaning_report.json").read_text(encoding="utf-8")
    )
    reconciliation_report = json.loads(
        (PROCESSED / "order_reconciliation_report.json").read_text(encoding="utf-8")
    )

    text = SQL_PATH.read_text(encoding="utf-8")
    sections = query_sections(text)
    if set(sections) != set(range(1, 13)):
        raise ValueError(f"Expected Q1-Q12 sections; found {sorted(sections)}.")

    output_questions: list[dict[str, object]] = []
    con = duckdb.connect(database=":memory:")
    original_cwd = Path.cwd()
    os.chdir(ROOT)
    try:
        for question_id in range(1, 13):
            query = sections[question_id]
            if question_id == 10:
                audit = cleaning_report["duplicate_audit"]
                exact_raw = audit["raw_exact_duplicate_rows"]
                exact_post_standardization = audit[
                    "canonicalized_exact_duplicate_rows_removed"
                ]
                cross_system = reconciliation_report["reconciliation_metrics"][
                    "cross_system_source_rows_collapsed"
                ]
                expected = saved_report["questions"][question_id - 1]["result"]
                result = {
                    "raw_exact_duplicate_rows_removed": exact_raw,
                    "post_standardization_exact_duplicate_rows_removed": (
                        exact_post_standardization
                    ),
                    "exact_duplicate_rows_removed_during_cleaning": (
                        exact_raw + exact_post_standardization
                    ),
                    "verified_cross_system_duplicate_rows_collapsed": cross_system,
                    "total_duplicate_rows_removed_or_collapsed_across_pipeline": (
                        exact_raw + exact_post_standardization + cross_system
                    ),
                    "test_rows_removed_separately_after_deduplication": cleaning_report[
                        "order_status"
                    ]["test_rows_removed_after_exact_dedup"],
                    "reproduction_method": "Recomputed from saved audit metadata; original ETL not rerun.",
                }
                matched = all(
                    result[key] == expected[key]
                    for key in (
                        "raw_exact_duplicate_rows_removed",
                        "post_standardization_exact_duplicate_rows_removed",
                        "exact_duplicate_rows_removed_during_cleaning",
                        "verified_cross_system_duplicate_rows_collapsed",
                        "total_duplicate_rows_removed_or_collapsed_across_pipeline",
                        "test_rows_removed_separately_after_deduplication",
                    )
                )
                output_questions.append(
                    {
                        "question": "Q10",
                        "method": "saved cleaning and reconciliation report arithmetic",
                        "result": result,
                        "matches_saved_business_report": matched,
                        "status": "PASS" if matched else "FAIL",
                    }
                )
                continue

            if not query:
                raise ValueError(f"Q{question_id} has no executable SQL.")
            cursor = con.execute(query)
            rows = rows_as_dicts(cursor)
            expected_question = saved_report["questions"][question_id - 1]
            matched = compare_rows(question_id, rows, expected_question)
            output_questions.append(
                {
                    "question": f"Q{question_id}",
                    "method": "executed saved DuckDB SQL",
                    "result": rows,
                    "matches_saved_business_report": matched,
                    "status": "PASS" if matched else "FAIL",
                }
            )
    finally:
        os.chdir(original_cwd)
        con.close()

    failures = [row for row in output_questions if row["status"] != "PASS"]
    output = {
        "status": "PASS" if not failures else "FAIL",
        "engine": f"DuckDB {duckdb.__version__}",
        "sql_source": str(SQL_PATH.relative_to(ROOT)),
        "business_report_source": "data/processed/business_questions_report.json",
        "questions_executed_or_recomputed": len(output_questions),
        "questions_passed": len(output_questions) - len(failures),
        "questions_failed": len(failures),
        "questions": output_questions,
        "limitations": [
            "Q10 is recomputed from saved cleaning/reconciliation report counts because the cleaning ETL source code is unavailable.",
            "Execution reproduces the saved business-question SQL and reconciles it to the existing report; it does not rebuild the cleaned or canonical datasets.",
        ],
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0 if not failures else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"Business-question reproduction failed: {type(error).__name__}: {error}", file=sys.stderr)
        raise
