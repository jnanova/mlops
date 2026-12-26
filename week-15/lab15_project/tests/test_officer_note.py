"""Tests of the officer's note (Lab 15): the settings in use must pass the evaluation, with the guardrails."""
from eval_note import accepted, evaluate, load_cases
from guardrails import check_note
from officer_note import fallback_note, load_prompt, load_settings


def test_the_model_version_is_pinned():
    assert "latest" not in load_settings()["model"]


def test_the_fallback_note_passes_the_checks():
    for case in load_cases():
        assert check_note(fallback_note(case), case["predicted_default"]) == []


def test_the_prompt_in_use_is_accepted():
    settings = load_settings()
    results, summary = evaluate(load_prompt(settings["prompt"]), settings, use_guardrails=True)
    assert accepted(summary), summary
