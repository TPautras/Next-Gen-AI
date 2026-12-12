#!/usr/bin/env python3
"""Independent recomputation for the cross-reviews A, B and C of TD 3.

It shares no code with td3/configurations.py, td3/analysis.py or the vote of
td1/skeleton-multi-llm-en.py. It starts again from the raw traces, the reference
and the prices, with exact fractions, then compares with the published tables.

    python3 td3/review_check.py
"""
import csv
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rows(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


TRACES = rows("td1/traces-td1.csv") + rows("td3/traces-day-model.csv")
REF = {r["case_id"]: r["revenue_cents"] for r in rows("td1/reference-td1.csv")}
PRICE = {r["model_id"].split("/")[1].split(":")[0]: (r["input_usd_per_million"], r["output_usd_per_million"])
         for r in rows("td3/day-prices.csv")}
CALLS = {}
for t in TRACES:
    CALLS.setdefault((t["model_requested"].split("/")[1].split(":")[0], t["case_id"]), []).append(t)
B, S, NORTH, QWEN, DOTS, LING = ("gpt-oss-120b", "gpt-oss-20b", "north-mini-code", "qwen3.8-27b",
                                 "dots-3-note-preview", "ling-3.0-flash-sante")
AGE_AT_DATE = {"C02", "C08", "C09", "C11", "C15", "C16", "C17", "C19"}
AGE = AGE_AT_DATE | {"C10", "C18"}
LINES = {  # line -> (models called on a question, votes needed)
    "1": lambda c: ([S], 1), "2": lambda c: ([B], 1), "3": lambda c: ([LING], 1),
    "4": lambda c: ([B, NORTH, QWEN], 2), "5": lambda c: ([B, S, LING], 2),
    "6": lambda c: ([B if c in AGE_AT_DATE else S], 1),
    "7": lambda c: ([B, NORTH, QWEN], 2) if c in AGE else ([S], 1),
    "8": lambda c: ([B, S, NORTH, QWEN, DOTS], 3)}


def recompute(rule, withdrawn=None):
    right = wrong = none = attempts = refused = known = costed = 0
    cost = F(0)
    for c in REF:
        models, k = rule(c)
        answers = []
        for m in models:
            if m == withdrawn:
                attempts, refused = attempts + 1, refused + 1
                continue
            for t in CALLS[(m, c)]:
                attempts += 1
                if not t["tokens_prompt"]:
                    refused += 1
                    continue
                known += 1
                if PRICE[m][0] != "N/A":
                    costed += 1
                    cost += (int(t["tokens_prompt"]) * F(PRICE[m][0]) + int(t["tokens_completion"]) * F(PRICE[m][1])) / 10**6
            answers.append(CALLS[(m, c)][-1]["value"])
        kept = [v for v in set(answers) if v and answers.count(v) >= k]
        if not kept:
            none += 1
        elif kept[0] == REF[c]:
            right += 1
        else:
            wrong += 1
    return [right, wrong, none, attempts, refused, known, costed], cost


def compare(path, withdrawn=None):
    bad = 0
    for r in rows(path):
        n = r["configuration"][0]
        counts, cost = recompute(LINES[n], withdrawn)
        published = [int(r[k]) for k in ("correct", "incorrect", "abstentions", "attempts", "access_failures",
                                         "known_usage_attempts", "costed_attempts")]
        total = r["api_equivalent_usd_ex_tax"]
        amount = r["known_subtotal_usd_ex_tax"] if total == "N/A" else total
        same = counts == published and (total == "N/A") == (counts[6] < counts[5]) and \
            (abs(float(cost) - float(amount)) < 5e-7 if amount != "N/A" else counts[6] == 0)
        bad += not same
        print(f"  line {n}: {counts} cost {float(cost):.8f} | published {published} {amount} -> {'same' if same else 'DIFFERENT'}")
    return bad


def upper_bound(wrong, n=20, z=1.96):
    """Solve |p_hat - p| = z sqrt(p(1-p)/n) for p > p_hat by bisection (no closed formula)."""
    p_hat, low, high = wrong / n, wrong / n, 1.0
    for _ in range(80):
        p = (low + high) / 2
        low, high = (p, high) if p - p_hat < z * (p * (1 - p) / n) ** 0.5 else (low, p)
    return low


def main():
    print("A and B. First table [right, wrong, no answer, attempts, refused, answered, costed]")
    bad = compare("td3/configuration-comparison.csv")
    print("A and B. Modified case, gpt-oss-120b withdrawn")
    bad += compare("td3/modified-case-table.csv", B)
    print("B. Votes of line 5 where one member is wrong")
    for c in REF:
        values = {m: CALLS[(m, c)][-1]["value"] for m in (B, S, LING)}
        if len(set(values.values())) > 1:
            print(f"  {c}: {values}, reference {REF[c]}")
    (o1, c1), (o2, c2), (o6, c6) = (recompute(LINES["1"]), recompute(LINES["2"]), recompute(LINES["6"], B))
    print(f"B. Total per question, line 1: {float(c1 / 20 + F(o1[1], 20) * 50 + F(o1[2], 20) * 5):.6f} USD")
    print(f"C. Tipping point E: {float((c2 - c1) / 20 / F(o1[1] - o2[1], 20)):.6f} USD")
    print(f"C. Tipping point A, modified case: {float((c1 / 20 + F(o1[1], 20) * 50 - c6 / 20) / F(o6[2], 20)):.4f} USD")
    for w in (0, 2, 3):
        print(f"C. Upper bound, {w} wrong of 20: {100 * upper_bound(w):.1f} %, x 50 = {50 * upper_bound(w):.2f} USD")
    print("All lines are the same." if not bad else f"{bad} line(s) differ.")
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
