# TD 3 report: quantifying and deciding

Session of 2026-12-11. Built on the TD 1 traces (2026-10-21, nature `real`) and on the data of the day (nature `replay`). No new model call. USD excluding tax, prices of 2026-12-02.

## Result

For a revenue figure shown to a customer, we recommend the **2-of-3 quorum of the day** (gpt-oss-120b, gpt-oss-20b, ling-3.0-flash-sante), with the vote as its check. With no majority, the question goes to an analyst. On the twenty questions it gives 20 right, 0 wrong, 0 with no answer. This is an observation on twenty questions: the 95 % interval of its error rate goes up to 16.1 %.

## Work completed

| Step | Result | Evidence |
|---|---|---|
| 1. Configuration table | Eight configurations at the prices of the day, two cost columns, coverage or N/A | `td3/configuration-comparison.csv`, `td3/cost-calculation.csv` |
| 1. One call by hand | gpt-oss-20b on C01: 0.00016030 USD | `td3/README.md` |
| 2. Decision | 50 USD per error, 5 USD per question with no answer (assumptions); total cost per question | `td3/decision.md` |
| 2. Three slides | One per TD: models compared, quorum and routing, control in production | `presentation/td-slides.pdf` |
| 3. Analysis | Tipping point 0.00126 USD per error; 0 wrong of 20 is 0 % to 16.1 %; eight limits | `td3/analysis.md` |
| 5. Modified case | gpt-oss-120b withdrawn: the quorum of the day goes to 15 / 0 / 5 and stays recommended; the withdrawal costs 1.25 USD per question | `td3/modified-case.md`, `td3/modified-case-table.csv` |
| 6. Sources | One line per figure of the third slide, and of the recommendation | `td3/slide3-sources.md` |
| 4. Cross-review | See the status written in each file | `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md` |

## Main figures

| Configuration | Right / wrong / no answer | API equivalent per question | Errors + no answer per question |
|---|---|---:|---:|
| gpt-oss-20b alone | 17 / 3 / 0 | 0.00020466 | 7.50 |
| gpt-oss-120b alone | 20 / 0 / 0 | 0.00039344 | 0.00 |
| day model alone | 18 / 2 / 0 | N/A | 5.00 |
| 2-of-3 of TD 2 | 18 / 0 / 2 | N/A | 0.50 |
| **2-of-3 of the day** | **20 / 0 / 0** | N/A | **0.00** |
| routing rule, first model | 20 / 0 / 0 | 0.00030086 | 0.00 |

Real spend is 0 on every line, in its own column (`td1/evidence/plans.md`, `cost_native`).

## Successes

- The day model makes the quorum better on this batch: no abstention, against 2 with the panel of TD 2. Its two errors (C18, C19) and the three of gpt-oss-20b (C02, C08, C11) are on different questions.
- In the modified case, the vote turns the loss of a model into 5 abstentions and no wrong answer.

## Failures and corrections

- The table and the decision of 2026-10-21 used the prices of 2026-10-05 and had no day model. They are replaced. The recommendation changes from "routing rule + 2-of-3 of TD 2 on age" to the quorum of the day.
- The old table counted access failures per question. They are now counted per refused call: 5 on the 2-of-3 of TD 2, not 1.
- The cost of the recommended quorum stays N/A: ling has no paid route. The known subtotal is 0.01196201 USD on 40 of 60 calls.

## Causes

Every wrong answer of the six models is on a question with an age filter. Ling reads "exactly 25 years old" as "turns 25 on that day": on C18 it keeps only the orders placed on the birthday (25290 in place of 62480), on C19 only the customers born 25 years earlier to the day (0 in place of 1990). The SQL is in `td3/traces-day-model.csv`.

**Hypothesis, not tested:** gpt-oss-120b and gpt-oss-20b, of the same family, may share errors on other questions.

## Replayed and simulated lines

- `replay`: the 20 lines of ling, supplied with the data of the day.
- `simulated`: the HTTP 404 calls of the modified case, built by `td3/configurations.py`. They are only in the files `td3/modified-case-*`.

## Limits

The full list is in `td3/analysis.md`. The two main ones: the questions are neither independent nor drawn from real traffic, and the reference values exist only on this test bench.

## Contributions

See `contributions.csv`.

## Next steps

- Verify a weekly random sample of real questions, and publish the error rate with its interval.
- Run the age boundary fixture of TD 2 before each delivery.
- Test a third model of another family with a dated price, to obtain a complete cost for the quorum.
