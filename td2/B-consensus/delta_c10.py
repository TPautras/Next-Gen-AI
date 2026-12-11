#!/usr/bin/env python3
"""Run the C10 delta diagnostic on td1/data/boutique.sqlite, opened read-only.

1. Runs the reference query of reference-td1.csv and the two queries returned by
   qwen3.8-27b and dots-3-note in TD 1 (read from traces-td1.csv, last attempt).
2. Runs delta-C10.sql: the customers and lines counted by the reference but
   missed (or wrongly added) by the faulty condition, then the reconciliation.
3. Checks that the delta rows account for the exact gap, and writes
   delta-c10-output.json.
"""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "td1"   # données et code partagés du TD 1
HERE = Path(__file__).resolve().parent
DB = KIT / "data" / "boutique.sqlite"
FAULTY = {("groq", "qwen/qwen3.8-27b"), ("openrouter", "dots-studio/dots-3-note-preview:free")}


def scalar(con, sql):
    return con.execute(sql).fetchone()[0]


def main():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

    reference_sql = next(r["sql"] for r in csv.DictReader(open(KIT / "reference-td1.csv", encoding="utf-8"))
                         if r["case_id"] == "C10")
    last = {}
    for r in csv.DictReader(open(KIT / "traces-td1.csv", encoding="utf-8")):
        if r["case_id"] == "C10" and (r["provider"], r["model_requested"]) in FAULTY:
            last[f'{r["provider"]}:{r["model_requested"]}'] = r["sql"]  # rows are chronological

    values = {"reference": scalar(con, reference_sql)}
    for model, sql in sorted(last.items()):
        values[model] = scalar(con, sql)

    statements = [s.strip() for s in (HERE / "delta-C10.sql").read_text(encoding="utf-8").split(";")
                  if s.strip() and not all(l.strip().startswith("--") or not l.strip() for l in s.splitlines())]
    detail_cur = con.execute(statements[0])
    cols = [d[0] for d in detail_cur.description]
    detail = [dict(zip(cols, row)) for row in detail_cur.fetchall()]
    rec_cur = con.execute(statements[1])
    reconciliation = dict(zip([d[0] for d in rec_cur.description], rec_cur.fetchone()))

    missed = sum(d["revenue_cents"] for d in detail if d["side"] == "missed by faulty")
    added = sum(d["revenue_cents"] for d in detail if d["side"] != "missed by faulty")
    gaps = {m: values["reference"] - v for m, v in values.items() if m != "reference"}
    checks = {
        "reference_matches_reconciliation": values["reference"] == reconciliation["reference_cents"],
        "faulty_models_match_faulty_condition": all(v == reconciliation["faulty_cents"]
                                                    for m, v in values.items() if m != "reference"),
        "delta_rows_account_for_gap": all(g == missed - added for g in gaps.values()),
    }
    out = {"case_id": "C10", "nature": "real queries from traces-td1.csv, executed on td1/data/boutique.sqlite",
           "values_cents": values, "gap_cents": gaps, "delta_rows": detail,
           "missed_cents": missed, "wrongly_added_cents": added,
           "reconciliation": reconciliation, "checks": checks}
    (HERE / "delta-c10-output.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("values:", values)
    print(f"{'customer_id':<12} {'birth_date':<11} {'lines':>5} {'first':<11} {'last':<11} {'cents':>8}  side")
    for d in detail:
        print(f"{d['customer_id']:<12} {d['birth_date']:<11} {d['order_lines']:>5} {d['first_order_day']:<11} "
              f"{d['last_order_day']:<11} {d['revenue_cents']:>8}  {d['side']}")
    print(f"missed {missed}, wrongly added {added}, gap {gaps}")
    print("reconciliation:", reconciliation)
    print("checks:", checks)
    if not all(checks.values()):
        raise SystemExit("delta does not account for the gap")


if __name__ == "__main__":
    main()
