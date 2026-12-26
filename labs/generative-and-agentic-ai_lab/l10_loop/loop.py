"""loop.py (Lab 10): an agent loop written from nothing.

A tool call is the JSON object {"tool": NAME, "args": {...}} that the model writes as its whole reply. The loop runs
the call, puts the result in the conversation as a "tool" message, and asks the model again, until the model
writes anything else (the final answer) or the step budget runs out. The tools and their JSON schemas are
agent.TOOLS; the shop that runs them is agent.Shop.

    validate(args, schema)          the problems of a call's arguments against a schema (an empty list if none)
    parse_call(text)                (name, args), or None for a final answer; ValueError when malformed
    dispatch(shop, name, args, tools)   the result text of a call, or an error text the model can read
    run_agent(policy, task, shop, max_steps, tools)   the loop; returns the trajectory
    classify(traj, task, shop)      what went wrong: "right", "step limit", "format", "invalid call",
                                    "wrong product", "ungrounded", "wrong"
    summarise(trajs, tasks, shops)  success rate, steps, calls and errors, overall and per kind
"""
import json
import re

import agent

TYPES = {"string": str, "number": (int, float), "integer": int, "object": dict, "boolean": bool}


def validate(args, schema):
    """schema: {"type": "object", "properties": {name: {"type": ..., "pattern": ...}}, "required": [...]}.
    Problems, in this order: args not a dict ("arguments must be an object", and stop); each required name
    missing ("missing 'id'"); each name not in properties ("unexpected 'x'"); each value of the wrong type
    ("'grams' must be number"; a bool is not a number); each string that does not match its pattern from the start
    to the end ("'id' does not match ^P[0-9]{4}$")."""
    # TODO 10.1: Checking arguments against a schema
    raise NotImplementedError("TODO 10.1")


def parse_call(text):
    """A reply whose stripped text starts with "{" is a tool call; anything else is the final answer (return None).
    A call must be valid JSON (else ValueError("not valid JSON: " + the decoder's msg)) and an object with a string
    "tool" and an object "args" (else ValueError("a call needs a string 'tool' and an object 'args'"))."""
    # TODO 10.2: Parsing a call
    raise NotImplementedError("TODO 10.2")


def dispatch(shop, name, args, tools):
    """tools: a list of schemas like agent.TOOLS. A name not in tools gives "error: unknown tool NAME" (and the
    shop is not called); arguments with problems give "error: " + the problems joined by "; " (not called);
    otherwise shop.call(name, args)."""
    # TODO 10.3: Running a call
    raise NotImplementedError("TODO 10.3")


def run_agent(policy, task, shop, max_steps=8, tools=agent.TOOLS):
    """Start from [system agent.SYSTEM, user task["question"]]. Each step: reply = policy(messages), appended as
    "assistant". A malformed reply (parse_call raises) adds the tool message "error: " + the reason and counts an
    error; a call adds the tool message dispatch(...) and counts a call (and an error too if that text starts with
    "error:"); anything else is the answer and ends the loop. Returns dict(answer (None at the step limit),
    messages, steps (replies made), calls, errors)."""
    # TODO 10.4: The loop
    raise NotImplementedError("TODO 10.4")


NUM = re.compile(r"-?\d+(?:\.\d+)?")


def classify(traj, task, shop):
    """The first that applies: "right" (agent.check passes); "step limit" (no answer); "format" (a reply that was
    not valid JSON or not a call object, i.e. a tool message starting "error: not valid JSON" or "error: a call
    needs"); "invalid call" (any other tool message starting "error:"); "wrong product" (some id of the task never
    appears in a tool result); "ungrounded" (lookup, scale or total: the first number of the answer appears in no
    tool message); otherwise "wrong"."""
    # TODO 10.5: A taxonomy of failures
    raise NotImplementedError("TODO 10.5")


def summarise(trajs, tasks, shops):
    """dict(n, success, steps, calls, errors (means over the trajectories), by_kind {kind: success rate})."""
    # TODO 10.6: Summing up a run
    raise NotImplementedError("TODO 10.6")
