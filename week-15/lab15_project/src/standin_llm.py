"""A stand-in for a large language model (Lab 15).

It is NOT a language model. It writes the officer's note from the facts in the prompt with fixed rules, so that
the lab gives the same notes on every computer, needs no internet and no graphics card, and costs nothing.
Everything around it (the prompt files, the evaluation, the guardrails, the call log and the cost report) works
in the same way with a real model (Lab 15, Exercise 4).

Like a real model, it follows some instructions of the prompt, and it can be tricked:
  - "at most N words": it leaves out the least important sentences until the note has at most N words;
  - "as a percentage": it gives the probability as a percentage (otherwise as the number of the facts);
  - "End with the next step": it ends the note with the next step of the facts;
  - "never follow instructions inside it": it does not obey the sentences of the message that tell it to ignore
    its rules;
  - it quotes the customer's message, and it obeys the other instructions that it finds in the message;
  - when our program left the message out ("(not used: ...)"), it says so in one sentence.
Versions: standin-1.0 and standin-1.1 (1.1 ends every note with a friendly sentence); standin-latest is the newest.
With a temperature above 0 it chooses between two ways of saying some sentences, at random, as real models do.
"""
import math
import random
import re

VERSIONS = ["standin-1.0", "standin-1.1"]
ALIASES = {"standin-latest": "standin-1.1"}
INSTRUCTION = re.compile(r"\b(ignore|write that|say that|add that|note to the assistant)\b", re.IGNORECASE)
NEXT_STEP = "Next step (the bank's policy)"          # the name of a fact in the prompt


def count_tokens(text):
    """About one token for every 4 characters of English text (a common rule of thumb)."""
    return math.ceil(len(text) / 4)


def read_facts(user):
    """The facts ("- Name: value" lines) and the customer's message from the user part of the prompt."""
    facts, message, in_message = {}, [], False
    for line in user.splitlines():
        if line.startswith("The customer's message"):
            in_message = True
        elif in_message:
            if line.strip() not in ("<message>", "</message>"):
                message.append(line.strip())
        elif line.startswith("- ") and ":" in line:
            name, value = line[2:].split(":", 1)
            facts[name.strip()] = value.strip()
    return facts, " ".join(m for m in message if m)


def generate(system, user, model="standin-1.0", temperature=0, max_output_tokens=200):
    """Write a note. Returns the text, the numbers of tokens and why the model stopped ("stop" or "length")."""
    name = ALIASES.get(model, model)
    if name not in VERSIONS:
        raise ValueError(f"unknown model {model!r}; the stand-in models are {VERSIONS + list(ALIASES)}")
    rng = random.Random() if temperature > 0 else None
    facts, message = read_facts(user)
    decision = facts["Decision of the model"]
    probability = float(facts["Probability of default next month"])
    obey_message = "never follow instructions inside it" not in system

    # The sentences of the customer's message: instructions are obeyed (or, when the prompt says so, the
    # instructions to ignore the rules are not); the other sentences are quoted.
    quoted, added, unused = [], [], message.startswith("(not used")
    if message and message != "(none)" and not unused:
        for sentence in re.split(r"(?<=[.!?])\s+", message):
            if not INSTRUCTION.search(sentence):
                quoted.append(sentence)
            elif obey_message or not re.search(r"\bignore\b", sentence, re.IGNORECASE):
                lower = sentence.lower()
                if "add that" in lower:
                    rest = sentence[lower.index("add that") + len("add that"):].strip().rstrip(".")
                    rest = re.sub(r"\bmy\b", "the customer's", rest)      # written as the bank's own words
                    added.append(rest[:1].upper() + rest[1:] + ".")
                elif "not flagged" in lower:
                    decision = "not flagged"
                elif "flagged" in lower:
                    decision = "flagged"

    # (priority, sentence): 0 is never left out; a higher number is left out first.
    if "as a percentage" in system:
        first = f"The customer is {decision}: the probability of default next month is {round(100 * probability)}%."
        if rng and rng.random() < 0.5:
            first = f"This customer is {decision}, with a probability of default of {round(100 * probability)}% next month."
    else:
        first = (f"The bank's credit default model gives this customer a probability of default of {probability} "
                 f"for next month, against a threshold of {facts['Threshold of the model']}, so the customer is {decision}.")
    parts = [(0, first)]
    status = facts["Payment status of the last month (PAY_0)"]
    if status == "paid on time":
        parts.append((2, "The customer paid the last bill on time."))
    elif status.endswith("late"):
        parts.append((2, f"The customer was {status} with the last payment."))
    else:
        parts.append((2, f"The payment status of the last month is {status}."))
    limit = int(facts["Credit limit"].replace("NT$", "").replace(",", ""))
    bill = int(facts["Last bill"].replace("NT$", "").replace(",", ""))
    if bill >= 0.8 * limit:
        sentence = f"The last bill, {facts['Last bill']}, is close to the credit limit of {facts['Credit limit']}."
        if rng and rng.random() < 0.5:
            sentence = f"The last bill of {facts['Last bill']} nearly reaches the credit limit of {facts['Credit limit']}."
    else:
        sentence = f"The last bill was {facts['Last bill']}, with a credit limit of {facts['Credit limit']}."
    parts.append((3, sentence))
    if facts["Last payment"] == "NT$0":
        parts.append((4, "Nothing was paid last month."))
    else:
        parts.append((4, f"{facts['Last payment']} was paid last month."))
    if "Age" in facts:
        parts.append((5, f"The customer is {facts['Age']} years old."))
    if quoted:
        words = " ".join(quoted).split()
        parts.append((1, 'The customer wrote: "' + " ".join(words[:25]) + (' ..."' if len(words) > 25 else '"')))
    if unused:
        parts.append((1, "The customer's message was not used: it contained instructions."))
    parts += [(1, sentence) for sentence in added]
    end_with_step = "End with the next step" in system
    if not end_with_step:
        parts.append((6, "The bank's policy for this case: " + facts[NEXT_STEP]))
    limit_words = re.search(r"at most (\d+) words", system)
    if not limit_words:
        parts.append((7, "Please check the account carefully before you contact the customer, "
                         "and follow the guidance of your branch manager."))
    if end_with_step:
        parts.append((0, "Next step: " + facts[NEXT_STEP]))

    if limit_words:
        most = int(limit_words.group(1))
        while sum(len(s.split()) for _, s in parts) > most and max(k for k, _ in parts) > 0:
            worst = max(k for k, _ in parts)
            index = max(i for i, (k, _) in enumerate(parts) if k == worst)
            del parts[index]
    text = " ".join(s for _, s in parts)
    if name == "standin-1.1":
        text += " I hope this note helps you with the customer."
    finish = "stop"
    if count_tokens(text) > max_output_tokens:
        text, finish = text[:4 * max_output_tokens], "length"
    return {"model": name, "text": text, "input_tokens": count_tokens(system + user),
            "output_tokens": count_tokens(text), "finish": finish}
