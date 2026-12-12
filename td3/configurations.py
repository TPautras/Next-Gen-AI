#!/usr/bin/env python3
"""TD 3: cost every attempt and quantify each configuration on the twenty
questions, at the prices of the day, then again with the modified case of the
day (openai/gpt-oss-120b withdrawn, HTTP 404). No network call.

Inputs:
- td1/traces-td1.csv            our batch of 2026-10-21, nature real
- td3/traces-day-model.csv      the day model, nature replay, as received
- td3/day-prices.csv            the dated prices of the day, as received

Outputs:
- td3/configuration-comparison.csv, td3/cost-calculation.csv        first table
- td3/modified-case-table.csv, td3/modified-case-cost-calculation.csv
- td2/A-quorum/vote-decisions-3of5.csv   the 3-of-5 vote on the five TD 1 models
- td3/templates/configuration-comparison-en.csv, td3/templates/cost-calculation-en.csv

Rules (TD 3 statement, step 1):
- one call = (input tokens x input price + output tokens x output price) / 1e6;
- output tokens = tokens_completion: the reasoning tokens are already inside;
- a call refused before any answer (HTTP 429, 404) stays in attempts and in
  access_failures, has no token counter and costs 0: its HTTP status is the proof;
- an answered call without a dated price of the exact same model makes the total
  N/A; the known subtotal and the coverage costed/known usage are given instead;
- real spend: cost_native when the provider gives it, otherwise 0 only from the
  evidence of the Free plan (td1/evidence/plans.md).

    python3 td3/configurations.py
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "td1"
spec = importlib.util.spec_from_file_location("skeleton", KIT / "skeleton-multi-llm-en.py")
skeleton = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = skeleton
spec.loader.exec_module(skeleton)

with (ROOT / "td3" / "day-prices.csv").open(newline="", encoding="utf-8") as stream:
    PRICES = {r["model_id"]: r for r in csv.DictReader(stream)}   # exact same model, USD excl. tax per million tokens
GROQ_FREE_PLAN_EVIDENCED = (KIT / "evidence" / "plans.md").exists() and \
    "groq_free_plan: confirmed" in (KIT / "evidence" / "plans.md").read_text(encoding="utf-8")

M120, M20, COH, QWEN, DOTS, LING = ("openai/gpt-oss-120b", "openai/gpt-oss-20b", "cohere/north-mini-code:free",
                              "qwen/qwen3.8-27b", "dots-studio/dots-3-note-preview:free",
                                    "inclusionai/ling-3.0-flash-sante:free")
PROVIDER = {M120: "groq", M20: "groq", QWEN: "groq", COH: "openrouter", DOTS: "openrouter", LING: "openrouter"}
PANEL3 = [M120, COH, QWEN]
PANEL_DAY = [M120, M20, LING]
PANEL5 = [M120, M20, COH, QWEN, DOTS]

# Routing rule of td2/C-routing/README.md, internal-dashboard use: the first model per family.
QUESTIONS = {q["id"]: q for q in json.loads((KIT / "questions-td1.json").read_text(encoding="utf-8"))["questions"]}


def routed_model(case_id: str) -> str:
    kind = QUESTIONS[case_id]["type"]
    if "age on a reference date" in kind:
        return M120
    return M20                       # period, product list, age at the time of the order and their mixes


def read_traces(path, nature):
    with (ROOT / path).open(newline="", encoding="utf-8") as stream:
        return [dict(r, trace_file=path) for r in csv.DictReader(stream) if r["nature"] == nature]


with (KIT / "reference-td1.csv").open(newline="", encoding="utf-8") as stream:
    REFERENCE = {r["case_id"]: int(r["revenue_cents"]) for r in csv.DictReader(stream)}
ATTEMPTS = read_traces("td1/traces-td1.csv", "real") + read_traces("td3/traces-day-model.csv", "replay")
LATEST = {}


def load(withdrawn=None):
    """Last attempt of each cell. A withdrawn model becomes one refused call (HTTP 404) per question."""
    global ATTEMPTS
    if withdrawn:
        refused = [dict(LATEST[(withdrawn, c)], sql="", value="", verdict="access_error", http_status="404",
                        error="model withdrawn (modified case of the day)", latency_ms="", tokens_prompt="",
                        tokens_completion="", tokens_reasoning="", cost_native="", attempts="1",
                        date_utc="2026-12-11", nature="simulated", trace_file="td3/modified-case-en.md") for c in sorted(QUESTIONS)]
        ATTEMPTS = [r for r in ATTEMPTS if r["model_requested"] != withdrawn] + refused
    for row in ATTEMPTS:
        LATEST[(row["model_requested"], row["case_id"])] = row


def attempts_of(model, case_id):
    return [r for r in ATTEMPTS if r["model_requested"] == model and r["case_id"] == case_id]


def cost_row(configuration, row):
    price = PRICES[row["model_requested"]]
    priced = price["input_usd_per_million"] != "N/A"
    pin, pout = price["input_usd_per_million"], price["output_usd_per_million"]
    answered = row["tokens_prompt"] != "" and row["tokens_completion"] != ""
    missing, equivalent = "", ""
    if not answered:
        assert row["http_status"] in ("429", "404"), "no token counter and no refusal status: cost would be N/A"
        missing, equivalent = f"tokens: refused before any answer (HTTP {row['http_status']}), cost 0", 0.0
    elif priced:
        equivalent = round((int(row["tokens_prompt"]) * float(pin) + int(row["tokens_completion"]) * float(pout)) / 1e6, 8)
    else:
        missing = "price: " + price["paid_route"]
    return {"configuration": configuration, "case_id": row["case_id"],
            "attempt_id": f"{row['cell_id']}#{row['attempts']}", "model_id": row["model_requested"],
            "provider": row["provider"], "nature": row["nature"], "input_tokens": row["tokens_prompt"],
            "output_tokens": row["tokens_completion"], "native_cost_usd_ex_tax": row["cost_native"],
            "paid_comparator": f"{price['paid_route']} {row['model_requested']}" if priced else "N/A",
            "input_usd_ex_tax_per_million": pin, "output_usd_ex_tax_per_million": pout,
            "price_date": price["price_date"], "price_source_url": price["price_source"],
            "calculated_api_equivalent_usd_ex_tax": "N/A" if equivalent == "" else f"{equivalent:.8f}",
            "evidence": f"{row['trace_file']} cell {row['cell_id']} attempt {row['attempts']} ({row['date_utc']})",
            "missing_fields": missing}


def proposal(model, case_id):
    row = LATEST.get((model, case_id), {})
    valid = row.get("verdict") in ("correct", "incorrect") and row.get("value", "") != ""
    return SimpleNamespace(provider=PROVIDER[model], model_requested=model,
                           value=int(row["value"]) if valid else None, verdict="executed" if valid else "error")


def configuration(name, panel_text, threshold, per_case, limitations):
    """per_case(case_id) -> (models called, decided value or None)."""
    rows, used, correct, incorrect, abstentions, elapsed_ms = [], [], 0, 0, 0, 0.0
    for case_id in sorted(QUESTIONS):
        models, value = per_case(case_id)
        for row in (r for m in models for r in attempts_of(m, case_id)):
            used.append(row)
            rows.append(cost_row(name, row))
            elapsed_ms += float(row["latency_ms"] or 0)
        if value is None:
            abstentions += 1
        elif value == REFERENCE[case_id]:
            correct += 1
        else:
            incorrect += 1
    assert correct + incorrect + abstentions == 20
    answered = [r for r in rows if r["input_tokens"] != ""]
    costed = [r for r in answered if r["calculated_api_equivalent_usd_ex_tax"] != "N/A"]
    subtotal = sum(float(r["calculated_api_equivalent_usd_ex_tax"]) for r in costed)
    complete = len(costed) == len(answered)
    groq = any(r["provider"] == "groq" and r["input_tokens"] != "" for r in rows)
    natures = {r["nature"] for r in rows}
    models = list(dict.fromkeys(r["model_id"] for r in rows))
    evidence = []
    if any(r["provider"] == "openrouter" for r in rows):
        evidence.append("OpenRouter: cost_native = 0 in the trace")
    if groq:
        evidence.append("Groq: Free plan, td1/evidence/plans.md, 2026-10-21")
    if len(answered) < len(rows):
        evidence.append("refused calls: HTTP status (429 in the trace, 404 in the modified case)")
    return {"configuration": name, "panel": panel_text, "threshold": threshold, "case_ids": "C01-C20",
            "nature": " + ".join(n for n in ("real", "replay", "simulated") if n in natures), "questions_submitted": 20,
            "correct": correct, "incorrect": incorrect, "abstentions": abstentions,
            "access_failures": len(rows) - len(answered), "attempts": len(rows),
            "known_usage_attempts": len(answered), "costed_attempts": len(costed),
            "input_tokens": sum(int(r["input_tokens"]) for r in answered),
            "output_tokens": sum(int(r["output_tokens"]) for r in answered),
            "elapsed_seconds": round(elapsed_ms / 1000, 1),
            "actual_spend_usd_ex_tax": "N/A" if groq and not GROQ_FREE_PLAN_EVIDENCED else "0",
            "actual_spend_evidence": "; ".join(evidence),
            "api_equivalent_usd_ex_tax": f"{subtotal:.8f}" if complete else "N/A",
            "known_subtotal_usd_ex_tax": f"{subtotal:.8f}" if costed or complete else "N/A",
            "api_equivalent_per_question_usd_ex_tax": f"{subtotal / 20:.8f}" if complete else "N/A",
            "price_date": "; ".join(f"{m.split('/')[-1]} {PRICES[m]['input_usd_per_million']} / "
                                     f"{PRICES[m]['output_usd_per_million']} on {PRICES[m]['price_date']}" for m in models),
            "price_source": "; ".join(dict.fromkeys(PRICES[m]["price_source"] for m in models)),
            "trace_file": "; ".join(dict.fromkeys(r["trace_file"] for r in used)),
            "limitations": f"coverage {len(costed)}/{len(answered)} answered calls costed; {limitations}"}, rows


def single(model):
    return lambda case_id: ([model], proposal(model, case_id).value)


def quorum(panel, k, decisions=None):
    def per_case(case_id):
        decision = skeleton.Orchestrateur.vote_k_sur_n(None, [proposal(m, case_id) for m in panel], k)
        if decisions is not None:
            decisions.append((case_id, decision))
        return panel, decision["value"] if decision["consensus"] else None
    return per_case


def routed_with_quorum(case_id):
    if "age" in QUESTIONS[case_id]["type"]:
        return quorum(PANEL3, 2)(case_id)
    return single(routed_model(case_id))(case_id)


def panel_text(panel):
    return " ".join(f"{PROVIDER[m]}:{m}" for m in panel)


def build(decisions5=None):
    configs = [
        configuration("1. gpt-oss-20b alone", panel_text([M20]), "1-of-1", single(M20), "no check"),
        configuration("2. gpt-oss-120b alone", panel_text([M120]), "1-of-1", single(M120), "no check"),
        configuration("3. day model alone (ling-3.0-flash-sante)", panel_text([LING]), "1-of-1", single(LING),
                      "no check; replayed lines, not measured by us; no paid route of this model"),
        configuration("4. 2-of-3 quorum of TD 2", panel_text(PANEL3), "2-of-3", quorum(PANEL3, 2),
                      "north-mini-code has no paid route"),
        configuration("5. 2-of-3 quorum of the day", panel_text(PANEL_DAY), "2-of-3", quorum(PANEL_DAY, 2),
                      "ling has no paid route; two members of the same family (gpt-oss)"),
        configuration("6. routing rule of TD 2 (first model)",
                      f"age on a reference date -> groq:{M120}; other families -> groq:{M20}", "1-of-1",
                      lambda c: single(routed_model(c))(c),
                      "no check; rule written from these same twenty results; first model unavailable on age: "
                      "deferral or abstention, so no answer today"),
        configuration("7. routing rule + 2-of-3 on age (customer use of TD 2)",
                      f"any age filter -> 2-of-3 of {panel_text(PANEL3)}; other families -> groq:{M20}", "mixed",
                      routed_with_quorum, "north-mini-code has no paid route; rule written from these same twenty results"),
        configuration("8. 3-of-5 quorum (five TD 1 models)", panel_text(PANEL5), "3-of-5",
                      quorum(PANEL5, 3, decisions5), "north-mini-code and dots have no paid route"),
    ]
    return [c[0] for c in configs], [r for c in configs for r in c[1]]


def write(path, rows):
    with (ROOT / path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def show(title, summaries):
    print(title)
    for s in summaries:
        print(f"  {s['configuration']:<56} {s['correct']:>2}/{s['incorrect']}/{s['abstentions']:<2}"
              f" attempts {s['attempts']:>3}, refused {s['access_failures']:>2},"
              f" costed {s['costed_attempts']}/{s['known_usage_attempts']},"
              f" total {s['api_equivalent_usd_ex_tax']}, known subtotal {s['known_subtotal_usd_ex_tax']},"
              f" per question {s['api_equivalent_per_question_usd_ex_tax']}")


def main() -> int:
    load()
    decisions5 = []
    summaries, cost_rows = build(decisions5)
    write("td3/configuration-comparison.csv", summaries)
    write("td3/cost-calculation.csv", cost_rows)
    write("td3/templates/configuration-comparison-en.csv", summaries)
    write("td3/templates/cost-calculation-en.csv", cost_rows)
    show("Prices of the day (right/wrong/no answer)", summaries)
    write("td2/A-quorum/vote-decisions-3of5.csv", [
        {"case_id": c, "nature": "real", "panel_k_of_n": "3-of-5",
         "decision": "consensus" if d["consensus"] else "abstention",
         "value_cents": "" if d["value"] is None else d["value"], "votes": d["votes"],
         "agreeing_models": " ".join(d["models"]), "reference_cents": REFERENCE[c],
         "matches_reference": ("yes" if d["value"] == REFERENCE[c] else "NO (wrong consensus)")
         if d["consensus"] else "n/a (abstained)"} for c, d in decisions5])

    load(withdrawn=M120)
    summaries, cost_rows = build()
    write("td3/modified-case-table.csv", summaries)
    write("td3/modified-case-cost-calculation.csv", cost_rows)
    show("Modified case: gpt-oss-120b withdrawn, HTTP 404 (right/wrong/no answer)", summaries)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
