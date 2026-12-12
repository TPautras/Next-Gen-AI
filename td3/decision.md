# TD 3: configuration table and decision

Every figure comes from `td3/configuration-comparison.csv` (rebuilt by `python3 td3/configurations.py`) or from `python3 td3/analysis.py`. USD excluding tax.

## Prices of the day

From `td3/day-prices.csv`, USD per million tokens.

| Model | Input | Output | Date and source |
|---|---:|---:|---|
| gpt-oss-120b | **0.33** (was 0.15) | **0.71** (was 0.60) | 2026-12-02, https://console.groq.com/docs/models |
| gpt-oss-20b | **0.17** (was 0.075) | **0.36** (was 0.30) | 2026-12-02, same page |
| qwen3.8-27b | 0.80 | 4.00 | 2026-12-02, same page, unchanged |
| north-mini-code, dots-3-note | N/A | N/A | 2026-10-14, no paid route of the exact same model |
| ling-3.0-flash-sante (day model) | N/A | N/A | 2026-12-02, no endpoint serves this model |

## Configuration table

| # | Configuration | Nature | Right / wrong / no answer | Attempts | Refused | Coverage | API equivalent, 20 questions | Per question | Real spend |
|---|---|---|---|---:|---:|---|---:|---:|---:|
| 1 | gpt-oss-20b alone | real | 17 / 3 / 0 | 20 | 0 | 20/20 | 0.00409322 | 0.00020466 | 0 |
| 2 | gpt-oss-120b alone | real | 20 / 0 / 0 | 20 | 0 | 20/20 | 0.00786879 | 0.00039344 | 0 |
| 3 | day model alone (ling) | replay | 18 / 2 / 0 | 20 | 0 | 0/20 | N/A | N/A | 0 |
| 4 | 2-of-3 of TD 2 (120b, north, qwen) | real | 18 / 0 / 2 | 64 | 5 | 39/59 | N/A, known subtotal 0.02753279 | N/A | 0 |
| 5 | **2-of-3 of the day (120b, 20b, ling)** | real + replay | **20 / 0 / 0** | 60 | 0 | 40/60 | N/A, known subtotal 0.01196201 | N/A | 0 |
| 6 | routing rule of TD 2, first model | real | 20 / 0 / 0 | 20 | 0 | 20/20 | 0.00601721 | 0.00030086 | 0 |
| 7 | routing rule + line 4 on age questions | real | 18 / 0 / 2 | 43 | 4 | 29/39 | N/A, known subtotal 0.01727373 | N/A | 0 |
| 8 | 3-of-5 of TD 1 | real | 16 / 0 / 4 | 104 | 5 | 59/99 | N/A, known subtotal 0.03162601 | N/A | 0 |

How to read it:

- **Coverage** is the calls that we can cost over the calls that returned an answer. A known subtotal is not the cost of the configuration, and it is not projected over a year.
- **Refused calls** (HTTP 429 on Qwen) stay in the attempts and cost 0. The proof is the HTTP status.
- **Real spend** is a separate column, never added to the equivalent. OpenRouter returns `cost_native = 0`. Groq returns no cost: the 0 rests on the Free plan recorded in `td1/evidence/plans.md` (2026-10-21).
- **The day model** is replayed: its counters are those of the run that produced the lines, not a consumption of the day. It is wrong on C18 and C19, two age questions.

## Use case: a revenue figure shown to a customer

A merchant asks, in the seller dashboard of a marketplace: "what did I sell to 25-year-old customers between March and June?" The figure is shown to that merchant as it is.

| Event | Cost | Origin |
|---|---:|---|
| A wrong figure is shown | 50 USD | Assumption of the sub-group, not measured: support ticket, correction and goodwill gesture |
| No answer | 5 USD | Assumption of the sub-group, not measured: a few minutes of an analyst |

In a company, the business gives these two costs. Both are written in USD so that they can be added to the cost of the calls without an exchange rate.

## Total cost per question

`calls per question + (wrong / 20) x 50 + (no answer / 20) x 5`

| # | Configuration | Calls | Errors | No answer | Total per question |
|---|---|---:|---:|---:|---:|
| 1 | gpt-oss-20b alone | 0.000205 | 3 of 20 x 50 = 7.50 | 0 of 20 | **7.500205** |
| 2 | gpt-oss-120b alone | 0.000393 | 0 of 20 | 0 of 20 | **0.000393** |
| 3 | day model alone | N/A | 2 of 20 x 50 = 5.00 | 0 of 20 | N/A (errors and no answer: 5.00) |
| 4 | 2-of-3 of TD 2 | N/A | 0 of 20 | 2 of 20 x 5 = 0.50 | N/A (0.50) |
| 5 | 2-of-3 of the day | N/A | 0 of 20 | 0 of 20 | N/A (**0.00**) |
| 6 | routing rule, first model | 0.000301 | 0 of 20 | 0 of 20 | **0.000301** |
| 7 | routing rule + vote on age | N/A | 0 of 20 | 2 of 20 x 5 = 0.50 | N/A (0.50) |

## Recommendation: the 2-of-3 quorum of the day (line 5)

**Its check is the vote.** A value is delivered only when two of gpt-oss-120b, gpt-oss-20b and ling return it. With no majority, nothing is delivered and the question goes to an analyst.

Lines 2 and 6 also show 0 wrong answers of 20, with a known total. We do not choose them, for two reasons:

1. **They have no check.** A single model gives no signal when it is wrong, and a figure shown to a customer needs a quorum or a deterministic check.
2. **0 of 20 is not 0 %.** The true error rate can reach 16.1 % (`td3/analysis.md`), which is 8.06 USD per question. The known part of the extra calls of line 5 is 0.01196201 / 20 = 0.000598 USD per question; the calls to ling have no price.

Among the configurations with a vote, line 5 has the lowest cost of errors and of questions with no answer: 0.00, against 0.50 for lines 4 and 7 and 1.00 for line 8. On this batch, the two others outvote each isolated error: gpt-oss-20b is wrong on C02, C08 and C11, ling on C18 and C19, never on the same question.

This replaces our recommendation of 2026-10-21 (line 7), which was made at the old prices and without the day model.

**Other uses.** For an internal dashboard, the routing rule alone (line 6, 0.000301 USD per question) is enough: a wrong figure is noticed and corrected internally. For an amount paid to a partner, keep a quorum, add the boundary fixture of `td2/B-consensus/wrong_consensus_check.py` and a human review.

## In production

There is no reference value for a new question. Three controls replace it:

1. **Before delivery:** read-only execution, one non-negative integer, the vote. We propose to add the age boundary fixture: it is the check that detected the wrong agreement on C10.
2. **Each week:** 50 questions drawn at random from real traffic, with enough age questions. An analyst writes the exact query. Wrong answers are counted per model version and published with their 95 % interval.
3. **Each day, from the call log:** abstentions, HTTP 429 and 404, model version returned, prompt fingerprint, cost per question.

The limits are in `td3/analysis.md`.
