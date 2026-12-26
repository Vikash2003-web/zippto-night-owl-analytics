# Zippto Night Owl — Experiment Analysis (M4)

## Executive summary

- **Randomization:** 21,098 free-delivery and 20,902 control users. The 50:50 sample-ratio test gives p=0.339; observed city and signup-tenure SMDs are all below 0.1.
- **Demand:** free delivery yields 0.7467 night orders per assigned user vs 0.6501 in control (**14.85% lift**, p=1.64e-10). Conversion differs by only 0.35 percentage points and is not significant (p=0.377).
- **Margin:** order-attributed contribution margin is ₹-24.58 per assigned free-delivery user vs ₹-5.41 in control; the difference is **₹-19.17**.
- **Novelty:** order-rate lift falls from 36.6% in week 1 to approximately zero by week 8. The customer-clustered trend is negative (p=5.37e-14).

## 1. Randomization check

All assignment rows are included. There are 42,000 unique users, all assigned on 2026-09-28, with no missing assignment fields, duplicate assignments, or unmatched customer records. Available characteristics are city and signup tenure (days from signup to assignment); demographics and other characteristics are not in the supplied schema. City is taken from the supplied customer snapshot because no historical city-at-assignment value is available.

| Group | Assigned users | Share |
|---|---:|---:|
| Control | 20,902 | 49.767% |
| Free delivery | 21,098 | 50.233% |

Two-sided 50:50 sample-ratio test: z=0.956, p=0.339.

| City | Control users | Control share | Free-delivery users | Free-delivery share | SMD |
|---|---:|---:|---:|---:|---:|
| Bengaluru | 7,119 | 34.06% | 7,255 | 34.39% | 0.007 |
| Gurugram | 3,798 | 18.17% | 3,729 | 17.67% | -0.013 |
| Hyderabad | 3,731 | 17.85% | 3,727 | 17.67% | -0.005 |
| Mumbai | 6,254 | 29.92% | 6,387 | 30.27% | 0.008 |

Signup tenure: 256.57 days (control) vs 253.62 (free delivery), SMD=-0.026. **Conclusion:** the groups appear balanced on observed characteristics; this does not establish balance on unobserved factors.

## 2. Conversion and order frequency

Since launch is 2026-09-28 00:00 IST. Night is [00:00, 04:00) IST; 04:00 is Day. Conversion is users with at least one delivered night order. All 42,000 assigned users are denominators, including zero-order users.

| Metric | Control | Free delivery | Difference / lift |
|---|---:|---:|---:|
| Night converters | 4,426 / 20,902 | 4,542 / 21,098 | — |
| Conversion rate (95% Wilson CI) | 21.18% (20.63–21.73%) | 21.53% (20.98–22.09%) | 0.35 pp (Newcombe 95% CI -0.43 to 1.14 pp) |
| Night orders | 13,589 | 15,754 | — |
| Orders per assigned user | 0.6501 | 0.7467 | 14.85% lift (user bootstrap 95% CI 10.13% to 19.83%) |
| Orders per night-converting user | 3.0703 | 3.4685 | 0.3982 |

Conversion: two-proportion z test p=0.3773, **not significant**. Orders per assigned user: user-level Welch test p=1.64e-10, significant. Orders per converter conditions on a post-assignment outcome and is descriptive, not an ITT causal effect.

## 3. Night AOV

AOV is total GMV / delivered night orders. 95% intervals use 2,000 user-cluster bootstrap replicates.

| Group | GMV | Orders | AOV (95% user-bootstrap CI) |
|---|---:|---:|---:|
| Control | ₹6,448,561.05 | 13,589 | ₹474.54 (₹470.81–₹478.31) |
| Free delivery | ₹7,491,593.21 | 15,754 | ₹475.54 (₹472.00–₹479.04) |

Difference (free delivery − control): ₹0.99 (95% bootstrap CI ₹-4.37 to ₹6.12). The interval includes zero; there is no clear AOV change.

The user-level CSV leaves AOV blank for users with zero night orders because AOV is undefined when the order denominator is zero; all other user-level metrics are populated.

## 4. Contribution margin

Net revenue uses actual discounts and fees: `round(0.22 × (GMV − discount) + delivery_fee, 2)`. Order-attributed CM then subtracts mapped rider cost, ₹7 packaging, and allocated night-store cost. Formula checks found 0 net-revenue mismatches and 0 order-CM mismatches.

| Per night order | Control | Free delivery |
|---|---:|---:|
| GMV / AOV | ₹474.54 | ₹475.54 |
| Discount | ₹10.97 | ₹10.73 |
| Delivery fee | ₹25.00 | ₹0.00 |
| Net revenue | ₹126.99 | ₹102.26 |
| Rider cost | ₹58.00 | ₹58.00 |
| Packaging cost | ₹7.00 | ₹7.00 |
| Allocated night-store cost | ₹70.30 | ₹70.17 |
| **Order-attributed CM / night order** | **₹-8.31** | **₹-32.91** |

| Per assigned user | Control | Free delivery | Free minus control |
|---|---:|---:|---:|
| Order-attributed CM | ₹-5.41 | ₹-24.58 | **₹-19.17** (95% CI ₹-20.50 to ₹-17.84) |
| CM per night order | ₹-8.31 (95% bootstrap CI ₹-9.49–₹-7.16) | ₹-32.91 (95% bootstrap CI ₹-34.04–₹-31.80) | **₹-24.60** (95% CI ₹-26.20 to ₹-23.02) |

The user-level Welch test for CM per assigned user gives p=6.89e-176. The free-delivery group has ₹0 observed delivery fee per night order vs ₹25 in control; discounts are similar (₹10.97 vs ₹10.73).

**Shared overhead:** ₹36,800.00 of zero-order store-night cost cannot be assigned to either arm from order-level records without an arbitrary allocation. It is reported separately. Arm metrics above exclude it; subtracting it from combined order-attributed arm CM reconciles to total system Night CM of ₹-668,313.50.

## 5. Statistical tests and assumptions

- Conversion: two-sided two-proportion z test on user-level binary outcomes; Wilson per-arm CIs, Newcombe risk-difference CI, and log risk-ratio CI.
- Order frequency and CM per assigned user: Welch tests on one aggregated observation per assigned user; large-sample normal-tail approximation is used for p-values.
- AOV and CM per order: percentile bootstrap resampling users within each arm (2,000 replicates), preserving within-user order clustering.
- Weekly trend: identity-link OLS treatment-by-week interaction on user-week order counts, with customer-clustered sandwich standard errors; this tests a linear average trend over complete weeks.
- The analysis assumes valid user-level randomization, consistent outcome attribution, and no interference. It does not adjust for unobserved characteristics or multiple outcome testing.

## 6. Weekly novelty effect

Weekly denominators include all assigned users in every week. Weeks 1–8 are complete; week 9 covers one day (2026-11-23), with no night orders in either arm. Week 9 is shown but excluded from the trend test.

| Week | Control orders / user | Free-delivery orders / user | Order-rate lift | Free minus control CM / user |
|---:|---:|---:|---:|---:|
| 1 | 0.07937 | 0.10840 | 36.57% | ₹-2.77 |
| 2 | 0.07889 | 0.10034 | 27.19% | ₹-2.63 |
| 3 | 0.08511 | 0.09536 | 12.05% | ₹-2.48 |
| 4 | 0.07904 | 0.09044 | 14.42% | ₹-2.20 |
| 5 | 0.08014 | 0.08830 | 10.19% | ₹-2.32 |
| 6 | 0.08148 | 0.09167 | 12.51% | ₹-2.30 |
| 7 | 0.08186 | 0.08797 | 7.47% | ₹-2.28 |
| 8 | 0.08425 | 0.08423 | -0.03% | ₹-2.19 |
| 9 (partial) | 0.00000 | 0.00000 | — | ₹0.00 |

The treatment×week interaction is **-0.00337 night orders per assigned user per week** (95% CI -0.00425 to -0.00250; z=-7.52, p=5.37e-14). The negative interaction supports a diminishing advantage through week 8; the partial week 9 zero is not evidence of a further decline.

## 7. Business recommendation

**Do not continue blanket free delivery under the measured economics.** Night orders per assigned user increase significantly by 14.85%, but conversion improves only 0.35 percentage points and is not significant. AOV also shows no clear change. The additional demand does not compensate for lower margin: order-attributed CM is ₹-19.17 lower per assigned user and ₹-24.60 lower per night order in free delivery. The demand advantage declines to approximately zero by week 8.

If Zippto has a longer-term retention hypothesis, run a targeted follow-up with a margin guardrail and pre-specified retention/LTV measures. Those longer-term outcomes are not measured here.

## Validation

All report checks passed. Input SHA-256 values match the existing cleaning and unit-economics manifests. The user-level CSV includes all assigned users; the weekly CSV reconciles to the night-order cohort. No input dataset was modified.

**Overall validation: PASS.**
