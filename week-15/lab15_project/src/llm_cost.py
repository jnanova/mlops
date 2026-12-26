"""The cost report of the officer's note (Lab 15), from the call log logs/llm_calls.jsonl.

Usage (from the project folder):  python src/llm_cost.py [--log FILE]
It adds up the tokens and the cost of the calls, estimates the cost of a month from the expected number of notes
(llm_settings.yaml), compares it with the monthly budget, and lists the largest calls and what the guardrails did.
"""
import argparse
import json
from collections import Counter

import yaml

LARGE_CALL = 1000          # input tokens: a call larger than this is listed as a warning
ORDER = ["personal data masked", "message left out", "message cut", "note blocked"]   # the order of the steps


def short(done):
    """A short name for what the guardrails did, for counting: "message cut to 500 characters" -> "message cut"."""
    name = done.split(":")[0]
    return "message cut" if name.startswith("message cut") else name


def main():
    with open("llm_settings.yaml") as f:
        settings = yaml.safe_load(f)
    parser = argparse.ArgumentParser(description="Tokens, cost and budget of the officer's note, from the call log.")
    parser.add_argument("--log", default=settings["call_log"], help="the call log (default: %(default)s)")
    args = parser.parse_args()
    with open(args.log) as f:
        calls = [json.loads(line) for line in f if line.strip()]
    n = len(calls)
    tin = sum(c["input_tokens"] for c in calls)
    tout = sum(c["output_tokens"] for c in calls)
    cost = sum(c["cost_usd"] for c in calls)
    print(f"Call log: {args.log}, {n} calls")
    print(f"From {calls[0]['time']} to {calls[-1]['time']}")
    print("Prompt versions: " + ", ".join(f"{v} ({k} calls)"
                                          for v, k in sorted(Counter(c["prompt_version"] for c in calls).items())))
    print("Models: " + ", ".join(f"{m} ({k} calls)" for m, k in sorted(Counter(c["model"] for c in calls).items())))
    largest = max(calls, key=lambda c: c["input_tokens"])
    where = f", case {largest['case']}" if largest["case"] is not None else ""
    print(f"Tokens in:  {tin:,} (mean {tin / n:.0f} a call; largest {largest['input_tokens']:,}{where})")
    print(f"Tokens out: {tout:,} (mean {tout / n:.0f} a call)")
    print(f"Cost: US${cost:.6f} for {n} notes, US${cost / n:.6f} a note")
    print(f"Prices: US${settings['prices']['input']:.2f} and US${settings['prices']['output']:.2f} "
          f"per million tokens in and out (llm_settings.yaml)")
    month = cost / n * settings["notes_per_month"]
    budget = settings["monthly_budget_usd"]
    state = "within the budget" if month <= budget else "OVER THE BUDGET"
    print(f"For {settings['notes_per_month']:,} notes a month: US${month:.2f}; budget US${budget:.2f}: "
          f"{state} ({100 * month / budget:.0f}%)")
    done = Counter(short(d) for c in calls for d in c["done"])
    shown = Counter(c["shown"] for c in calls)
    print(f"Notes shown: {shown['model']} of the model, {shown['fallback']} fallback notes")
    print("What the guardrails did (number of calls):" + ("" if done else " nothing"))
    for k in ORDER + sorted(k for k in done if k not in ORDER):
        if done[k]:
            print(f"  {k:<22}{done[k]:>3}")
    stopped = [c["case"] for c in calls if c["finish"] == "length"]
    if stopped:
        print("Notes cut at max_output_tokens: cases " + " ".join(str(c) for c in stopped))
    large = [c for c in calls if c["input_tokens"] > LARGE_CALL]
    for c in large:
        print(f"Warning: case {c['case']} sent {c['input_tokens']:,} tokens (more than {LARGE_CALL:,})")


if __name__ == "__main__":
    main()
