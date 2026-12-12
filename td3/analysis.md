# TD 3: tipping point, uncertainty, limits

Every figure is printed by `python3 td3/analysis.py`, from `td3/configuration-comparison.csv` and `td3/modified-case-table.csv`. USD excluding tax. An error costs 50 USD and a question with no answer 5 USD (assumptions, `td3/decision.md`).

## Tipping point: the cost of an error

- **Configurations:** gpt-oss-20b alone (line 1) and gpt-oss-120b alone (line 2).
- **Number that moves:** the cost of an error, E. Both lines have 0 questions with no answer, so the cost of an abstention plays no role.

```
0.00020466 + 3/20 x E = 0.00039344 + 0/20 x E
E = (0.00039344 - 0.00020466) / (3/20)
E = 0.00018878 / 0.15
E = 0.00126 USD
```

**Under 0.00126 USD per error, gpt-oss-20b alone is cheaper. Above, gpt-oss-120b alone is cheaper.** Our use case, at 50 USD per error, is about 40,000 times above: the price of the calls does not drive the decision.

We do not compute this point for the recommended quorum (line 5): the day model has no price, so the cost of its calls is N/A. Between lines 2 and 5, both at 0 wrong of 20, the cost of an error cannot move the decision on this batch; the choice rests on the need for a check.

## Second tipping point: the cost of an abstention

In the modified case, gpt-oss-20b alone (line 1, 3 wrong of 20) is compared with the routing rule (line 6, 8 of 20 with no answer). The number that moves is the cost of an abstention, A.

```
0.00020466 + 3/20 x 50 = 0.00009840 + 8/20 x A
A = 18.75 USD
```

**Under 18.75 USD per abstention, the routing rule that abstains is cheaper. Above, gpt-oss-20b alone is cheaper.** Our use case, at 5 USD, is under it: it is better to give no answer than to let the errors of gpt-oss-20b through.

## Uncertainty of the twenty questions

95 % Wilson interval, n = 20, z = 1.96:

| Wrong of 20 | Configurations | Observed | 95 % interval | Errors at the upper bound |
|---:|---|---:|---|---:|
| 0 | lines 2, 4, **5**, 6, 7, 8 | 0 % | **0 % to 16.1 %** | **8.06 USD per question** |
| 2 | line 3 (day model alone) | 10 % | 2.8 % to 30.1 % | 15.05 |
| 3 | line 1 (gpt-oss-20b alone) | 15 % | 5.2 % to 36.0 % | 18.02 |

**The decision read again at the upper bound.** Our decision uses the frequency "0 wrong of 20". At 16.1 %, the quorum of the day costs 0.1611 x 50 = 8.06 USD per question in errors, not 0.00.

- Compared at their upper bounds, the quorum stays cheaper than gpt-oss-20b alone: 8.06 against 18.02. The recommendation holds.
- But 8.06 is above the 7.50 *observed* for gpt-oss-20b, and the two intervals overlap. Twenty questions do not prove that the quorum is better.
- gpt-oss-120b alone has the same interval. The batch does not separate it from the quorum; the vote is kept because it gives a signal when the models disagree.

To write "under 1 %", about 300 verified questions with no error are needed (rule of three, 3 / n).

## Limits

1. **The questions are neither independent nor drawn from real traffic.** They share one database and a few wordings. The intervals above assume independent questions, so the true uncertainty is larger.
2. **The reference values exist only on this test bench.** In production, a new question has none, and these error counts cannot be computed.
3. **The lines of the day model are replayed**, not measured by us.
4. **Twenty questions** give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.
5. **Choices made on the same twenty results.** The routing rule was written from them, and the quorum of the day is evaluated on them. The results are optimistic.
6. **Same family.** gpt-oss-120b and gpt-oss-20b can share an error, and two votes are then enough to accept a wrong value. Agreement is not proof: on C10, Qwen and Dots agree on 119410 and the reference is 558980.
7. **One draw per question**, at temperature 0, with one account per provider.
8. **Costs.** 50 and 5 USD are assumptions. The equivalent covers plain text, with no cache, tools or discount.
