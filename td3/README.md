# TD 3: quantifying and deciding

Built on the TD 1 traces only, no new model call. Report: [`reports/td3.md`](../reports/td3.md).

| File | Content |
|---|---|
| `configurations.py` | Costs every attempt and quantifies each configuration; also writes `td2/A-quorum/vote-decisions-3of5.csv` and the filled `templates/*-en.csv` |
| `cost-calculation.csv` | One row per attempt used by a configuration |
| `configuration-comparison.csv` | One row per configuration: API equivalent, real spend, coverage |
| `templates/*-en.csv` | The same two tables plus contributions, under the kit's own day-of column names |
| `decision.md` | Recommended configuration and its limits |

```
python3 td3/configurations.py
```

`demo/demo-one-question.sh` (no arguments) makes one additional **live** call — outside this "no new model call" rule and outside the TD 1 batch's own files, but still a call `td1/modeles-autorises.json` did not pre-approve ("no new call required for TD2/TD3; any additional experiment has its own separate budget validated by the instructor"). Ask before running it live at the table; `--replay` replays the stored response instead and makes no call.
