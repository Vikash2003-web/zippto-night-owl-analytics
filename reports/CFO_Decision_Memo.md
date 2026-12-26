# CFO Decision Memo: Zippto Night Owl

**Decision deadline:** CFO review
**Decision requested:** Discontinue blanket free delivery for night orders; approve a targeted, margin-controlled pilot only if a longer-term retention case is to be tested.
**Basis:** M3 unit economics, M4 randomized experiment, and validated project reports.

## Executive Summary

The Night Owl proposition does not currently demonstrate adequate economics or durable incremental demand. Night delivery is a negative-contribution segment: **night contribution margin is -₹22.78 per delivered night order**, versus **₹97.17 for a day order**. The program also requires **₹36,800 in zero-order store-night overhead**, which remains separate because no order exists to absorb it.

Free delivery increased measured order frequency, with **14.85% more night orders per assigned user**. However, conversion increased only **+0.35 percentage points**, and this change was not statistically significant (**p=0.377**). The promotion also reduced contribution margin by **₹19.17 per assigned user**. Demand impact was strongest initially and faded to approximately zero by week 8.

**Recommendation:** Do not continue free delivery as a blanket night-order benefit under the current economics. Hold expansion pending a targeted pilot with a delivery-fee floor or cost guardrail and a pre-specified retention/lifetime-value measure.

## Night vs Day Unit Economics

| Metric | Night | Day |
|---|---:|---:|
| Contribution margin per delivered order | **-₹22.78** | **₹97.17** |

Night economics combine net revenue, rider cost, packaging cost and night-store cost. The night comparison includes **₹36,800 of store-night overhead attributable to zero-delivery store-nights**. This cost is excluded from order-attributed comparison by definition and must remain visible in any CFO total, rather than being assigned arbitrarily to orders or experiment arms.

**CFO implication:** A strategy that increases night order count may still destroy value unless incremental demand generates enough net revenue and order margin to cover rider, packaging and store-night costs.

## Free Delivery Experiment Results

| Result | Verified finding |
|---|---|
| Demand | Free delivery increased night orders per assigned user by **14.85%** |
| Conversion | Free delivery conversion lift was **+0.35 percentage points**, from control to treatment; the result was not statistically significant (**p=0.377**) |
| Contribution margin | Free delivery reduced contribution margin by **₹19.17 per assigned user** |
| Novelty/duration | The demand lift faded to approximately zero by week 8 |

The experiment included all assigned users in its denominators, including users with no qualifying night orders. Free delivery therefore produced more night order frequency, but the evidence does not establish a reliably improved conversion rate or sufficient contribution margin compensation.

## Key Business Risks

1. **Negative unit economics:** Night orders have negative contribution margin before counting the separate zero-order store-night overhead.
2. **Margin destruction from waiver:** The experiment's per-assigned-user contribution margin impact was negative by ₹19.17.
3. **Weak conversion evidence:** The +0.35 percentage-point conversion result is not statistically significant.
4. **Novelty decay:** The demand effect was approximately zero by week 8, reducing confidence in an enduring benefit.
5. **Fixed-cost exposure:** The ₹36,800 zero-order store-night overhead remains incurred even on store-nights with no delivered night orders.

## Final Business Recommendation

**Do not roll out blanket free delivery.** Retain night operations only where there is a separate approved economics or strategic justification, and require each future decision to account for the full night-store overhead.

Before another national or citywide launch:

- Test a **narrow, margin-capped offer** rather than blanket free delivery.
- Require a **pre-set contribution-margin guardrail** and continue user-level denominator and assignment discipline.
- Measure **week-over-week retention and longer-term value**, because the observed demand lift faded by week 8.
- Report zero-order store-night overhead separately so it is not hidden in order-level averages.

**Decision:** Approve evaluation of a targeted pilot only. Do not approve blanket expansion.

## Figure Validation Summary

| Memo figure | Validated source | Actual result | Status |
|---|---|---|---|
| Night contribution margin per order: -₹22.78 | `data/processed/unit_economics_report.json` (`night_day_comparison`) | -₹22.78 per delivered night order | PASS |
| Day contribution margin per order: ₹97.17 | `data/processed/unit_economics_report.json` (`night_day_comparison`) | ₹97.17 per delivered day order | PASS |
| Free-delivery demand lift: 14.85% | `data/processed/experiment_analysis_report.json` (`night_orders_per_assigned_user`) | 14.854997818945147% | PASS |
| Conversion lift: +0.35 percentage points; p=0.377 | `data/processed/experiment_analysis_report.json` (`conversion`) | 0.3530997532200236 percentage points; p=0.37727945772138965 | PASS |
| CM impact: -₹19.17 per assigned user | `data/processed/experiment_analysis_report.json` (`contribution_margin_per_assigned_user`) | -₹19.171166886364574 | PASS |
| Demand lift approximately zero by week 8 | `data/processed/experiment_weekly_results.csv` and M4 report novelty analysis | Week 8 lift is -0.0288639764%; trend is negative | PASS |
| Zero-order store-night overhead: ₹36,800 | `data/processed/unit_economics_report.json` (`metrics` and Night comparison) | ₹36,800 unallocated zero-order overhead | PASS |
