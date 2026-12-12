# Cross-review B: the outcomes and the decision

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
| Line 5, right / wrong / no answer | 20 / 0 / 0 | 20 / 0 / 0 | yes |
| Line 4, right / wrong / no answer | 18 / 0 / 2 | 18 / 0 / 2 | yes |
| Vote of line 5 on C18 | 62480 | 120b 62480, 20b 62480, ling 25290: 62480 kept with 2 votes | yes |
| Questions of line 5 where one member is wrong | C02, C08, C11 (20b); C18, C19 (ling) | the same five | yes |
| Line 1, total per question | 7.500205 USD | 7.500205 USD | yes |
| Modified case, line 5 | 15 / 0 / 5 | 15 / 0 / 5 | yes |

## What was found

- No difference in the outcomes or in the total costs.
- `td2/C-routing/README.md` still named the panel of TD 2 for a figure shown to a customer, while `td3/decision.md` recommends the quorum of the day.

## What was fixed

- A note at the top of `td2/C-routing/README.md` now says that TD 3 replaces this panel. Fixed in the commit that adds this review.

## Findings of the reviewers

Checked by hand by Fotsing Dan on 2026-12-12:

| Item | Value in the repository | Value found | Same? |
|---|---|---|---|
| gpt-oss-20b alone, total cost per question: 0.00020466 + (3/20) x 50 | 7.500205 USD | 7.500205 USD | yes |
| Vote of line 5 on C18 | 62480 kept with 2 votes | gpt-oss-120b 62480, gpt-oss-20b 62480, ling 25290: 62480 wins | yes |

No difference found on these two items. The other items above were recomputed by the script only.
