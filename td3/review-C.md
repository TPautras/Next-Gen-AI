# Cross-review C: the tipping point, the interval and the limits

> **Status: human review done on the items listed under "Findings of the reviewers"; the other figures were recomputed by a script written with AI assistance.**

| | |
|---|---|
| Reviewer | Fotsing Dan |
| Date of the human review | 2026-12-12 |
| Automated recomputation | 2026-12-12, `python3 td3/review_check.py`, on commit `7e3fd39` |

The script starts again from the raw traces, the reference and the prices, and shares no code with the scripts that it checks.

## What was recomputed

| Item | Value in the repository | Value recomputed | Same? |
|---|---|---|---|
| Tipping point, cost of an error | 0.00126 USD | 0.001259 USD | yes |
| Tipping point, cost of an abstention (modified case) | 18.75 USD | 18.7503 USD | yes |
| Upper bound, 0 wrong of 20 | 16.1 %, 8.06 USD | 16.1 %, 8.06 USD | yes |
| Upper bound, 2 wrong of 20 | 30.1 %, 15.05 USD | 30.1 %, 15.05 USD | yes |
| Upper bound, 3 wrong of 20 | 36.0 %, 18.02 USD | 36.0 %, 18.02 USD | yes |

The upper bounds were found by bisection, not with the formula of `td3/analysis.md`.

## What was found

- No difference in the figures.
- `td3/modified-case.md` gave the interval but did not read the new decision again at the upper bound.

## What was fixed

- The paragraph "Read again at the upper bound" is added to `td3/modified-case.md`: 9.31 USD per question. Fixed in the commit that adds this review.

## Findings of the reviewers

Checked by hand by Fotsing Dan on 2026-12-12:

| Item | Value in the repository | Value found | Same? |
|---|---|---|---|
| Tipping point, cost of an error: (0.00039344 - 0.00020466) / 0.15 | 0.00126 USD | 0.00126 USD | yes |

No difference found on this item. The other items above were recomputed by the script only.
