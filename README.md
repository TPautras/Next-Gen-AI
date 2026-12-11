# Next-Generation AI: trustworthy generative AI (ESILV, TD 1 to TD 3)

This is the repository of one sub-group for the three lab sessions of the module. Five free models turn twenty revenue questions into SQLite queries. Each query runs read-only and is judged against a reference computed independently. On top of those traces the repository builds a k-of-n vote, a routing rule and a cost comparison.

| | |
|---|---|
| Sub-group | Thomas Pautras, Azel Ouabdesselam, Vladimir Varenne--Welnovski, Arthur Belloc, Anne-Marie Faye, Lucas Gerzes |
| Members | Thomas Pautras, Azel Ouabdesselam, Vladimir Varenne-Welnovski, Arthur Belloc, Anne-Marie Faye, Lucas Gerzes  (six members; protocol roles A to G shared, see `contributions.csv`) |
| Pack version | 2026-10-18-students-1 at the time of the TD 1 batch (`td1/modeles-autorises.json`, `td1/kit/manifest-students.json`, models dated 2026-10-14). `td1/kit/` was later refreshed to 2026-11-18-students-5 (`td1/kit/manifest.json`); the five authorised models and the data are unchanged between the two, only wording and the TD 2/3 statements were updated. |
| Database | `td1/data/boutique.sqlite`, SHA-256 `0077e235adc2ca647b484e3083c98a6d7cae3ef3655ce366a299caf13398fec2`, identical to `td1/data/manifest.json` (seed 20260925) |
| Environment | Linux, Python 3.13.7, SQLite 3.50.4 (Python module), `requests` 2.34.2 for `check_access.py` only |
| Batch | 2026-10-21, 100 cells and 104 attempts, nature `real`; one Groq account (A, B, D) and one OpenRouter account (C, E) |

## Results in one paragraph

- **Single models:** gpt-oss-120b 20/20; gpt-oss-20b 17/20; Qwen3.8-27B 16/20, with one cell unfinished after two HTTP 429; north-mini-code 14/20; dots-3-note 13/20. Every failure involves an age filter.
- **Votes:** the 2-of-3 vote makes 18 correct decisions and abstains twice, with no wrong consensus. The 3-of-5 vote makes 16 correct decisions and abstains four times.
- **Wrong agreement:** in this batch, Qwen and Dots agree on the same wrong value for C10. The cause is the same incomplete age formula in both. A boundary fixture detects it.
- **Recommendation:** for a figure shown to a customer, route period and product questions to gpt-oss-20b and send any age question to a 2-of-3 quorum, with abstention to a human.

## Repository layout

```
.
├── README.md
├── contributions.csv
├── td1/                    TD 1 and the shared base of the whole project
│   ├── README.md
│   ├── data/               boutique.sqlite, CSV files, manifest.json
│   ├── traces/             raw traces per operator (A to E), batch log
│   ├── reference/          reference builder and independent check
│   ├── evidence/           access check, plans
│   ├── oral/               TD 1 oral preparation (LaTeX source and PDF)
│   ├── kit/                original kit: statements, guides, cost method, course/
│   ├── skeleton-multi-llm-en.py, sandbox_sqlite.py, check_access.py, verify-data.py
│   └── traces-td1.csv/.jsonl, reference-td1.csv, questions-td1.json, ...
├── td2/
│   ├── README.md
│   ├── A-quorum/           vote, tests, review-1.md, review-2.md, atelier-vote.py
│   ├── B-consensus/        wrong consensus (C10), review-1.md, review-2.md
│   └── C-routing/          routing rule and simulator, review-1.md, review-2.md
├── td3/                    README, cost worksheet, decision, slides/, demo/
├── presentation/           three Beamer slides (one per TD), LaTeX source and PDF
└── reports/                td1.md, td2.md, td3.md
```

## Repository layout

```
.
├── README.md
├── contributions.csv
├── td1/                    TD 1 and the shared base of the whole project
│   ├── README.md
│   ├── data/               boutique.sqlite, CSV files, manifest.json
│   ├── traces/             raw traces per operator (A to E), batch log
│   ├── reference/          reference builder and independent check
│   ├── evidence/           access check, plans
│   ├── oral/               TD 1 oral preparation (LaTeX source and PDF)
│   ├── kit/                original kit: statements, guides, cost method, course/
│   ├── skeleton-multi-llm-en.py, sandbox_sqlite.py, check_access.py, verify-data.py
│   └── traces-td1.csv/.jsonl, reference-td1.csv, questions-td1.json, ...
├── td2/
│   ├── README.md
│   ├── A-quorum/           vote, tests, atelier-vote.py, review-1.md, review-2.md
│   ├── B-consensus/        wrong consensus (C10), review-1.md, review-2.md
│   └── C-routing/          routing rule and simulator, review-1.md, review-2.md
├── td3/                    README, cost worksheet, decision, slides/, demo/
├── presentation/           three Beamer slides (one per TD), LaTeX source and PDF
└── reports/                td1.md, td2.md, td3.md
```

## Where things are

| Deliverable | File |
|---|---|
| References (TD 1) | `td1/reference-td1.csv`, built by `td1/reference/build_reference.py`, checked by `td1/reference/independent_check.py` |
| Raw traces, all attempts | `td1/traces-td1.csv` and `td1/traces-td1.jsonl` (merged); per operator `td1/traces/traces-{A..E}.csv` and `td1/traces/state-{A..E}.jsonl`; console log `td1/traces/batch-log-2026-10-21.txt` |
| Comparison and pivot | `td1/model-question-comparison-en.csv`, `td1/pivot-models-x-questions.md` |
| Five-model sheet | `td1/five-model-summary-en.csv` |
| Prompts, verbatim | `td1/prompts-en.md` |
| Access check, plans | `td1/evidence/check-access-2026-10-21.txt`, `td1/evidence/plans.md` |
| Vote (TD 2) | `Orchestrateur.vote_k_sur_n` in `td1/skeleton-multi-llm-en.py`; tests in `td2/A-quorum/voting-tests.csv`; decisions in `td2/A-quorum/vote-decisions.csv` (2-of-3) and `td2/A-quorum/vote-decisions-3of5.csv` |
| Wrong consensus | `td2/B-consensus/README.md` (real case C10 and synthetic DEMO-VOTE) |
| Routing rule and simulator | `td2/C-routing/README.md`, `td2/C-routing/routing-simulator-before.jsonl`, `td2/C-routing/routing-simulator-after.jsonl` |
| Costs and decision (TD 3) | `td3/cost-calculation.csv`, `td3/configuration-comparison.csv`, `td3/decision.md`, same figures under the kit's own column names in `td3/templates/*-en.csv` |
| Three slides | `td3/slides/slides.html` (open in a browser, arrow keys) |
| Three Beamer slides (TD 1, TD 2, TD 3) | `presentation/td-slides.tex`, compiled to `presentation/td-slides.pdf` |
| Demo for the table check | `td3/demo/demo-one-question.sh` (one live or replayed call, used to answer "where does this figure come from" at the table; TD 3 hand-in needs no video) |
| Session reports | `reports/td1.md`, `reports/td2.md`, `reports/td3.md` |
| TD 1 oral preparation (personal notes, in French) | `td1/oral/td1-oral.tex`, compiled to `td1/oral/td1-oral.pdf` |
| Contributions | `contributions.csv` |

## Replay from a fresh clone

No key is needed except for the two commands marked "network".

```bash
python3 td1/verify-data.py                       # data integrity, last object "ok": true
python3 td1/check_access.py --no-network         # Python and database checks
python3 td1/reference/build_reference.py         # twenty references from the read-only base
python3 td1/reference/independent_check.py       # recompute them in Python from the CSV files: 20/20 agree
python3 td1/build_summaries.py                  # merge traces, comparison CSV, pivot, family counts
python3 td1/skeleton-multi-llm-en.py --rates --state td1/traces-td1.jsonl
python3 td2/A-quorum/atelier-vote.py                      # four synthetic examples
python3 td2/A-quorum/vote_tests.py                    # vote contract tests, 12/12
python3 td2/A-quorum/vote_all.py                      # 2-of-3 on the twenty questions
python3 td2/B-consensus/wrong_consensus_check.py         # C10 and the boundary fixture
python3 td2/B-consensus/demo_vote_toy.py                 # synthetic DEMO-VOTE
python3 td2/C-routing/atelier-routage.py                   # simulator, supplied rule
python3 td2/C-routing/routage-adapte.py                # simulator, our rule
python3 td3/configurations.py                # cost worksheet, configuration table, 3-of-5 decisions
bash td3/demo/demo-one-question.sh --replay      # demo without network (nature replay)
latexmk -pdf -cd td1/oral/td1-oral.tex          # TD 1 oral preparation document (needs a LaTeX distribution)
latexmk -pdf -cd presentation/td-slides.tex     # three Beamer slides, one per TD
```

The two network commands need keys:

```bash
# Keys stay in environment variables, never in the repository.
export GROQ_API_KEY=...  OPENROUTER_API_KEY=...
uv run --with requests python td1/check_access.py            # network: 3 Groq + 2 OpenRouter probe calls
bash td3/demo/demo-one-question.sh               # network: ONE call (gpt-oss-120b, C10), files in td3/demo/
```

The TD 1 batch was produced one operator at a time, as follows. Re-running these commands on the same `--state` files makes no call, because every cell is either verified or at its two-attempt limit.

```bash
python3 td1/skeleton-multi-llm-en.py --run --models groq:openai/gpt-oss-120b --state td1/traces/state-A.jsonl --out td1/traces/traces-A.csv
python3 td1/skeleton-multi-llm-en.py --run --models groq:openai/gpt-oss-20b --state td1/traces/state-B.jsonl --out td1/traces/traces-B.csv
python3 td1/skeleton-multi-llm-en.py --run --models openrouter:cohere/north-mini-code:free --state td1/traces/state-C.jsonl --out td1/traces/traces-C.csv
python3 td1/skeleton-multi-llm-en.py --run --models groq:qwen/qwen3.8-27b --state td1/traces/state-D.jsonl --out td1/traces/traces-D.csv
python3 td1/skeleton-multi-llm-en.py --run --models openrouter:dots-studio/dots-3-note-preview:free --state td1/traces/state-E.jsonl --out td1/traces/traces-E.csv
```

## Kit files kept unchanged

`td2/C-routing/atelier-routage.py`, `td2/A-quorum/atelier-vote.py`, `td1/check_access.py`, `td1/sandbox_sqlite.py`, `td1/verify-data.py`, `td1/schema.sql`, `td1/questions-td1.json`, `td1/modeles-autorises.json`, `td1/kit/portefeuille-modeles-2026-09-28.csv`, `td1/kit/manifest-students.json`, `td1/data/`. The only change to `td1/skeleton-multi-llm-en.py` is the body of `vote_k_sur_n`. When the repository was reorganised, the workshop scripts only had the path to the shared base adjusted.

## Open blocks

- The references have not yet been compared with the instructor's answer key.
- Batches C and E ran on the same OpenRouter account. The protocol asks for two distinct accounts.

**Not open, decided by design:** the cost per question of the recommended configuration (`td3/decision.md`) stays N/A because north-mini-code has no documented paid route of the same model. Completing it would mean swapping a panel member or pricing a sixth model, both of which `td1/modeles-autorises.json` reserves for a separate, instructor-validated budget ("no sixth model in the selection"; "no new call required" for TD2/TD3). The known subtotal and its coverage are given instead.

TD 3's hand-in explicitly asks for no video; `td3/demo/demo-one-question.sh` is kept only to answer, live at the table, where a given figure comes from.
