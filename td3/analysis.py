#!/usr/bin/env python3
"""TD 3: total cost per question, tipping points and 95 % intervals, computed
from the two tables written by td3/configurations.py. No network call.

    python3 td3/analysis.py
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ERROR, ABSTENTION = 50.0, 5.0     # USD, assumptions of the sub-group, see td3/decision.md
Z, N = 1.96, 20


def table(name):
    with (HERE / name).open(newline="", encoding="utf-8") as stream:
        return {r["configuration"][0]: r for r in csv.DictReader(stream)}


def wilson(wrong, n=N):
    p = wrong / n
    scale = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / scale
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / scale
    return max(0.0, centre - half), centre + half


def outcome_cost(row):
    """Errors + questions with no answer, USD per question, without the calls."""
    return int(row["incorrect"]) / N * ERROR + int(row["abstentions"]) / N * ABSTENTION


def costs(title, rows):
    print(title)
    for row in rows.values():
        calls, part = row["api_equivalent_per_question_usd_ex_tax"], outcome_cost(row)
        total = "N/A" if calls == "N/A" else f"{float(calls) + part:.6f}"
        print(f"  {row['configuration']:<56} calls {calls:>10} + errors {row['incorrect']} of 20 x {ERROR:g}"
              f" + no answer {row['abstentions']} of 20 x {ABSTENTION:g} (= {part:.2f}) -> total {total}")


def main():
    day, modified = table("configuration-comparison.csv"), table("modified-case-table.csv")
    costs("Total cost per question, prices of the day (USD)", day)
    costs("Total cost per question, gpt-oss-120b withdrawn (USD)", modified)
    print(f"Withdrawal, errors + no answer, line 5: {outcome_cost(modified['5']) - outcome_cost(day['5']):.2f} USD per question")

    def calls(row):
        return float(row["api_equivalent_per_question_usd_ex_tax"])
    gap = calls(day["2"]) - calls(day["1"])
    avoided = int(day["1"]["incorrect"]) - int(day["2"]["incorrect"])
    print(f"Tipping point 1, cost of an error E, line 1 against line 2: {gap:.8f} / ({avoided}/20) = {gap / (avoided / N):.6f} USD")
    a = (calls(modified["1"]) + outcome_cost(modified["1"]) - calls(modified["6"])) / (int(modified["6"]["abstentions"]) / N)
    print(f"Tipping point 2, cost of an abstention A, line 1 against line 6, modified case: {a:.4f} USD")

    print("95 % Wilson intervals")
    for wrong in range(4):
        low, high = wilson(wrong)
        print(f"  {wrong} wrong of 20: {100 * low:.1f} % to {100 * high:.1f} %; errors at the upper bound: {high * ERROR:.2f} USD per question")


if __name__ == "__main__":
    main()
