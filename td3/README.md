# TD 3: quantifying and deciding

Built on the traces of TD 1 (nature `real`) and on the data of the day (nature `replay`). No new model call. Report: [`reports/td3.md`](../reports/td3.md).

## Rebuild the tables

From the root of the repository, Python standard library only, no key and no network:

```bash
python3 td3/configurations.py   # both tables and both cost worksheets
python3 td3/analysis.py         # total cost per question, tipping points, intervals
```

On Windows, use `python` in place of `python3`.

## Files

| File | Content |
|---|---|
| `day-prices.csv`, `traces-day-model.csv`, `traces-day-model.jsonl`, `modified-case-en.md` | The data and the modified case of the day, as received |
| `configurations.py` | Computes the first table and the table of the modified case |
| `configuration-comparison.csv` | **The configuration table**, prices of the day: the six required lines, plus lines 7 and 8 |
| `cost-calculation.csv` | One row per call of each configuration: tokens, price, date, source, cost |
| `decision.md` | Use case, cost of an error, total cost per question, recommendation |
| `analysis.py`, `analysis.md` | Tipping points, 95 % interval, limits |
| `modified-case.md`, `modified-case-table.csv`, `modified-case-cost-calculation.csv` | The modified case: gpt-oss-120b withdrawn |
| `../presentation/td-slides.pdf` | **The three slides**, one per TD |
| `slides/slides.html` | Earlier deck of 2026-10-21, at the prices of 2026-10-05, without the day model. Kept for history, replaced by the deck above |
| `slide3-sources.md` | Each figure of the third slide linked to its evidence |
| `review-A.md`, `review-B.md`, `review-C.md` | Review of each pair's work; the status of the human review is written in each file |
| `review_check.py` | Independent recomputation used by the reviews, with no code shared with the other scripts |
| `templates/` | The same tables under the file names of the course templates |
| `demo/demo-one-question.sh` | Replays one stored call with `--replay`. Without argument it makes one live call, outside the batch |

## One call computed by hand

Question C01, model `openai/gpt-oss-20b`, trace line `groq:openai/gpt-oss-20b:C01` in `td1/traces-td1.csv` (line 118, attempt 1).

| Item | Value | Where |
|---|---:|---|
| Input tokens (`tokens_prompt`) | 638 | trace line |
| Output tokens (`tokens_completion`, reasoning already inside) | 144 | trace line |
| Input price | 0.17 USD per million | `td3/day-prices.csv`, Groq Developer, 2026-12-02 |
| Output price | 0.36 USD per million | same line |

```
(638 x 0.17 + 144 x 0.36) / 1,000,000
= (108.46 + 51.84) / 1,000,000
= 160.30 / 1,000,000
= 0.00016030 USD excl. tax
```

The script gives the same value: first data row of `td3/cost-calculation.csv`.
