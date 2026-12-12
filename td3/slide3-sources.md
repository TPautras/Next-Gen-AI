# Sources of the third slide

Slide: page 3 of `presentation/td-slides.pdf` (source `presentation/td-slides.tex`), "In production there is no reference: how to catch errors blind?". Commands run from the root of the repository.

## Figures on the slide

| Figure on the slide | Value | Evidence | Inputs |
|---|---|---|---|
| Check 2, abstentions of the vote | 2 (of 20 questions) | `td2/A-quorum/vote-decisions.csv`, cases C10 and C17; also `td3/configuration-comparison.csv`, line 4, `abstentions` | `td1/traces-td1.csv`, models gpt-oss-120b, north-mini-code and qwen3.8-27b. Panel of TD 2, not the recommended quorum of the day |
| Check 2, shared wrong logic | case C10 | `td2/B-consensus/README.md`, case 1 | `td1/traces-td1.csv`, case C10: qwen3.8-27b and dots-3-note both return 119410; reference 558980 in `td1/reference-td1.csv` |
| Check 3, fixture | 1100 expected, 100 returned (cents) | `td2/B-consensus/wrong-consensus-check-output.json`, printed by `python3 td2/B-consensus/wrong_consensus_check.py` | Fixture built in the same script; SQL returned by Qwen and Dots on C10 |
| Check 4, observed errors | 0 of 20 | `td3/configuration-comparison.csv`, line 4, `incorrect` (also line 5) | Same trace lines as check 2 |
| Check 4, upper bound | 16.1 % | `python3 td3/analysis.py`, "95 % Wilson intervals", 0 wrong of 20; formula in `td3/analysis.md` | p = 0, n = 20, z = 1.96 |

## Figures of the recommended configuration

These figures are not on the slide. They support the decision given with it.

| Figure | Value | Evidence |
|---|---|---|
| 2-of-3 of the day, right / wrong / no answer | 20 / 0 / 0 | `td3/configuration-comparison.csv`, line 5 |
| Cost of its calls | N/A, 40 of 60 calls costed | Same line; ling has no paid route in `td3/day-prices.csv` |
| After the withdrawal of gpt-oss-120b | 15 / 0 / 5 | `td3/modified-case-table.csv`, line 5 |
| Cost of the withdrawal | 1.25 USD per question | `python3 td3/analysis.py`, line "Withdrawal" |
| Tipping point, 20b against 120b | 0.00126 USD per error | `python3 td3/analysis.py`, line "Tipping point 1" |
| Errors at the upper bound | 8.06 USD per question | `python3 td3/analysis.py`, 0 wrong of 20 |

## One cost back to the tokens

gpt-oss-20b alone, **0.00020466 USD per question**:

1. **Trace lines:** `groq:openai/gpt-oss-20b:C01` to `groq:openai/gpt-oss-20b:C20` in `td1/traces-td1.csv`, one attempt each; call by call, the first 20 rows of `td3/cost-calculation.csv`.
2. **Sums:** `tokens_prompt` 12814, `tokens_completion` 5319.
3. **Price line:** `td3/day-prices.csv`, `openai/gpt-oss-20b`, Groq Developer, 0.17 / 0.36 USD per million, 2026-12-02, https://console.groq.com/docs/models.
4. **Calculation:** (12814 x 0.17 + 5319 x 0.36) / 1,000,000 = 0.00409322 USD, divided by 20 questions = 0.00020466 USD.
