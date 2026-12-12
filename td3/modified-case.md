# TD 3: modified case of the day

**The fact:** `openai/gpt-oss-120b` is withdrawn. Every call is refused with HTTP 404: no value, no tokens, cost 0. No other route serves this model. Statement: `td3/modified-case-en.md`.

The new table is `td3/modified-case-table.csv`, computed by `python3 td3/configurations.py` from the same traces. The refused calls are built by the script, so their nature is `simulated`; they are never counted as real calls. Each one is a row of `td3/modified-case-cost-calculation.csv`.

## 1. The new table

USD excluding tax, prices of 2026-12-02.

| # | Configuration | Right / wrong / no answer | Attempts | Refused | Coverage | API equivalent, 20 questions | Per question |
|---|---|---|---:|---:|---|---:|---:|
| 1 | gpt-oss-20b alone | 17 / 3 / 0 | 20 | 0 | 20/20 | 0.00409322 | 0.00020466 |
| 2 | gpt-oss-120b alone | 0 / 0 / 20 | 20 | 20 | 0/0 | 0.00000000 | 0.00000000 |
| 3 | day model alone (ling) | 18 / 2 / 0 | 20 | 0 | 0/20 | N/A | N/A |
| 4 | 2-of-3 of TD 2 | 12 / 0 / 8 | 64 | 25 | 19/39 | N/A, known subtotal 0.01966400 | N/A |
| 5 | **2-of-3 of the day** | **15 / 0 / 5** | 60 | 20 | 20/40 | N/A, known subtotal 0.00409322 | N/A |
| 6 | routing rule of TD 2, first model | 12 / 0 / 8 | 20 | 8 | 12/12 | 0.00196799 | 0.00009840 |
| 7 | routing rule + line 4 on age questions | 12 / 0 / 8 | 43 | 14 | 19/29 | N/A, known subtotal 0.01235656 | N/A |
| 8 | 3-of-5 of TD 1 | 14 / 0 / 6 | 104 | 25 | 39/79 | N/A, known subtotal 0.02375722 | N/A |

## 2. The new decision

Same use case (figure shown to a customer), same costs: 50 USD per error, 5 USD per question with no answer.

| # | Configuration | Calls | Errors | No answer | Total per question |
|---|---|---:|---:|---:|---:|
| 1 | gpt-oss-20b alone | 0.000205 | 3 of 20 x 50 = 7.50 | 0 of 20 | **7.500205** |
| 2 | gpt-oss-120b alone | 0.000000 | 0 of 20 | 20 of 20 x 5 = 5.00 | **5.000000** |
| 3 | day model alone | N/A | 2 of 20 x 50 = 5.00 | 0 of 20 | N/A (errors and no answer: 5.00) |
| 4 | 2-of-3 of TD 2 | N/A | 0 of 20 | 8 of 20 x 5 = 2.00 | N/A (2.00) |
| 5 | 2-of-3 of the day | N/A | 0 of 20 | 5 of 20 x 5 = 1.25 | N/A (**1.25**) |
| 6 | routing rule, first model | 0.000098 | 0 of 20 | 8 of 20 x 5 = 2.00 | **2.000098** |

**Recommendation: keep the 2-of-3 quorum of the day (line 5).** It has the lowest cost of errors and of questions with no answer, 1.25 USD per question. **Its check is the vote:** gpt-oss-120b stays in n = 3, so gpt-oss-20b and ling must return the same value. Otherwise the question goes to an analyst.

## 3. The difference explained

| # | Changes? | Why |
|---|---|---|
| 1 | No | It never calls gpt-oss-120b. |
| 2 | Yes | The 20 calls are refused: 20 access failures, no tokens, cost 0.00786879 to 0, and 20 right answers become 20 questions with no answer. |
| 3 | No | It never calls gpt-oss-120b. |
| 4 | Yes | Attempts stay at 64; refused calls go from 5 to 25 (5 HTTP 429 and 20 HTTP 404); coverage from 39/59 to 19/39. North and Qwen must agree. Right answers go from 18 to 12, no answer from 2 (C10, C17) to 8 (C02, C08, C09, C10, C11, C15, C17, C19). |
| 5 | Yes | Attempts stay at 60; refused calls go from 0 to 20; coverage from 40/60 to 20/40. Right answers go from 20 to 15. No answer on C02, C08, C11 (gpt-oss-20b is wrong) and C18, C19 (ling is wrong). Wrong answers stay at 0. |
| 6 | Yes | The rule sends the 8 questions on age at a reference date to gpt-oss-120b (C02, C08, C09, C11, C15, C16, C17, C19): 8 refused calls. The rule then says defer, or use the same model on a paid route, or abstain. No route serves the model any more, so there is no answer today. Coverage goes from 20/20 to 12/12, the cost from 0.00601721 to 0.00196799, right answers from 20 to 12. |
| 7 | Yes | Period and product questions stay on gpt-oss-20b. The 10 age questions follow line 4: 10 more refused calls (4 to 14), coverage from 29/39 to 19/29, right answers from 18 to 12, no answer from 2 to 8. |
| 8 | Yes | 3 of the 4 remaining models must agree. Refused calls go from 5 to 25, coverage from 59/99 to 39/79, right answers from 16 to 14, no answer from 4 to 6 (C11 and C15 are added). |

**Does the recommendation change? No.** Line 5 stays first among the configurations with a check, and its errors and questions with no answer (1.25) stay under those of every other line. Its full total is N/A.

**What the withdrawal costs: 1.25 USD per question** for our use case, that is 1.25 - 0.00, errors and questions with no answer. The calls part of this difference is N/A because ling has no price. The whole cost comes from abstentions: no wrong answer is added on these twenty questions. 

**Read again at the upper bound.** 0 wrong of 20 means 0 % to 16.1 %. At 16.1 %, line 5 costs 8.06 + 1.25 = 9.31 USD per question in errors and abstentions, against 18.02 for gpt-oss-20b alone at its own upper bound (3 wrong of 20, 36.0 %). The recommendation holds, but the intervals overlap: twenty questions do not prove it. The limits of `td3/analysis.md` apply here too.
