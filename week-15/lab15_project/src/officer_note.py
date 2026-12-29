"""The officer's note (Lab 15): a short note in plain words about one answer of the service, for the branch officer.
A language model writes the note; the decision itself always comes from the credit default model of the service.

Usage (from the project folder):
    python src/officer_note.py CASE_FILE              one note; CASE_FILE holds one case (JSON)
    python src/officer_note.py --batch CASES_FILE     one note for each line of CASES_FILE (JSON lines)
Options: --prompt PROMPT_FILE (instead of the prompt of llm_settings.yaml), --no-guardrails (only in evaluations).

A case is a line of the prediction log (the inputs of the customer and the answer of the service) and the latest
message of the customer. The model, the prompt, the prices and the limits are in llm_settings.yaml. Every call of
the model is written to the call log, logs/llm_calls.jsonl.
"""
import argparse
import json
import os
import textwrap
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
import yaml

import guardrails
import standin_llm


def load_settings(path="llm_settings.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def load_prompt(path):
    """A prompt file: its name, its version, and the two parts of the prompt (system and user)."""
    with open(path) as f:
        prompt = yaml.safe_load(f)
    prompt["file"] = str(path)
    return prompt


def payment_status(code):
    """The words for a code of PAY_0 (T1): -1 paid on time, 1 to 8 months late; -2 and 0 are not described."""
    if code == -1:
        return "paid on time"
    if code >= 1:
        return "one month late" if code == 1 else f"{code} months late"
    return f"code {code} (not described in the data)"


def next_step(case):
    """The next step of the bank's decision table (T5) for one answer of the service. (Rule 1 of the table, for a
    customer who is already on a payment plan, needs data that the service does not have.)"""
    if not case["predicted_default"]:
        return "No action is needed."                                                     # rule 4
    if case["probability_of_default"] >= 0.80:
        return "Call the customer and refer the case to a credit officer to review the credit limit."   # rule 2
    return "Call the customer and offer a payment plan."                                  # rule 3


def prompt_values(case, message):
    """The values that fill the gaps {...} of the prompt files."""
    inputs = case["inputs"]
    return {
        "decision": "flagged" if case["predicted_default"] else "not flagged",
        "probability": case["probability_of_default"],
        "threshold": case["threshold"],
        "pay_0": payment_status(inputs["PAY_0"]),
        "limit": f"{inputs['LIMIT_BAL']:,}",
        "bill": f"{inputs['BILL_AMT1']:,}",
        "payment": f"{inputs['PAY_AMT1']:,}",
        "age": inputs["AGE"],
        "next_step": next_step(case),
        "message": message,
    }


def fallback_note(case):
    """The note that the officer gets when the model's note fails a check (a degraded mode, T39): written by this
    program from the facts, without the model."""
    decision = "flagged" if case["predicted_default"] else "not flagged"
    return (f"The customer is {decision}: the probability of default next month is "
            f"{round(100 * case['probability_of_default'])}%. The assistant's note failed the checks and is not "
            f"shown. Next step: {next_step(case)}")


def call_model(system, user, settings):
    """Ask the model for a note: the stand-in of this lab, or a real model behind an HTTP API (Lab 15, Exercise 4)."""
    if settings["model"].startswith("standin"):
        return standin_llm.generate(system, user, settings["model"], settings["temperature"],
                                    settings["max_output_tokens"])
    headers = {}
    if os.environ.get("LLM_API_KEY"):                  # a key is a secret: never in a file, never in Git
        headers["Authorization"] = "Bearer " + os.environ["LLM_API_KEY"]
    body = {"model": settings["model"], "temperature": settings["temperature"],
            "max_tokens": settings["max_output_tokens"],
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    answer = requests.post(settings["api_url"], json=body, headers=headers, timeout=120).json()
    return {"model": answer.get("model", settings["model"]),
            "text": answer["choices"][0]["message"]["content"].strip(),
            "input_tokens": answer["usage"]["prompt_tokens"], "output_tokens": answer["usage"]["completion_tokens"],
            "finish": answer["choices"][0].get("finish_reason", "")}


def cost_usd(input_tokens, output_tokens, prices):
    """The price of one call: the prices are in US dollars per million tokens."""
    return (input_tokens * prices["input"] + output_tokens * prices["output"]) / 1_000_000


def write_note(case, prompt, settings, use_guardrails=True, log_file=None):
    """The note for one case, with what the guardrails did, the tokens and the cost (and one line in the log)."""
    message, done = case.get("message", ""), []
    if use_guardrails:
        message, done = guardrails.prepare_message(message, settings["guardrails"]["max_message_characters"])
    elif not message.strip():
        message = "(none)"
    user = prompt["user"].format(**prompt_values(case, message))
    start = time.perf_counter()
    answer = call_model(prompt["system"], user, settings)
    seconds = time.perf_counter() - start
    note, problems = answer["text"], guardrails.check_note(answer["text"], case["predicted_default"])
    if use_guardrails and problems:
        note = fallback_note(case)
        done.append("note blocked: " + ", ".join(problems))
    result = {"case": case.get("case"), "prompt": prompt["file"], "prompt_version": prompt["version"],
              "model": answer["model"], "temperature": settings["temperature"], "guardrails": use_guardrails,
              "done": done, "model_note": answer["text"], "note": note, "sent": prompt["system"] + "\n" + user,
              "input_tokens": answer["input_tokens"], "output_tokens": answer["output_tokens"],
              "finish": answer["finish"], "seconds": round(seconds, 4),
              "cost_usd": cost_usd(answer["input_tokens"], answer["output_tokens"], settings["prices"])}
    if log_file:
        Path(log_file).parent.mkdir(exist_ok=True)
        line = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        line.update({k: result[k] for k in ("case", "prompt", "prompt_version", "model", "temperature", "done",
                                            "input_tokens", "output_tokens", "finish", "seconds", "cost_usd")})
        line["shown"] = "fallback" if any(d.startswith("note blocked") for d in done) else "model"
        with open(log_file, "a") as f:
            f.write(json.dumps(line) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description="Write the officer's note for one case, or for each case of a file.")
    parser.add_argument("case_file", nargs="?", help="a JSON file with one case")
    parser.add_argument("--batch", help="a JSON lines file with one case on each line")
    parser.add_argument("--prompt", help="a prompt file, instead of the prompt of llm_settings.yaml")
    parser.add_argument("--no-guardrails", action="store_true", help="no checks before and after the model")
    args = parser.parse_args()
    settings = load_settings()
    prompt = load_prompt(args.prompt or settings["prompt"])
    if args.batch:
        with open(args.batch) as f:
            cases = [json.loads(line) for line in f if line.strip()]
    elif args.case_file:
        with open(args.case_file) as f:
            cases = [json.load(f)]
    else:
        parser.error("give a CASE_FILE or --batch CASES_FILE")
    for case in cases:
        r = write_note(case, prompt, settings, not args.no_guardrails, settings["call_log"])
        if args.batch:
            shown = "fallback note" if any(d.startswith("note blocked") for d in r["done"]) else "model's note"
            print(f"case {r['case']:>2}: {r['input_tokens']:>4} + {r['output_tokens']:>3} tokens, {shown}"
                  + (f"; {'; '.join(r['done'])}" if r["done"] else ""))
        else:
            print(f"Prompt: {r['prompt']} (version {r['prompt_version']})")
            print(f"Model: {r['model']}, temperature {r['temperature']}")
            print("Guardrails: " + ("; ".join(r["done"]) if r["done"] else "nothing to do") if r["guardrails"]
                  else "Guardrails: off")
            print("Note:")
            print(textwrap.fill(r["note"], 78, initial_indent="  ", subsequent_indent="  "))
            print(f"Tokens: {r['input_tokens']} in, {r['output_tokens']} out; cost US${r['cost_usd']:.6f}")
    if args.batch:
        print(f"{len(cases)} notes; the call log is {settings['call_log']}")


if __name__ == "__main__":
    main()
