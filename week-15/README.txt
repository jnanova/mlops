Week 15 code

lab15_project/     The project as it should look at the end of Lab 15,
                   without the exercises (as in the Week 14 lab14_project).
                   It is the Week 14 lab14_project with 13 new files:
                   - llm_settings.yaml: the settings of the officer's note
                     (the model, pinned to standin-1.0; the prompt in use;
                     the temperature; the limits; the prices; the budget;
                     the call log);
                   - prompts/officer_note_v1.yaml and
                     prompts/officer_note_v2.yaml: the two versions of the
                     prompt (T43);
                   - eval/officer_note_cases.jsonl: the evaluation set of
                     20 cases (T44);
                   - examples/note_case.json: one case, the example
                     customer of Lab 4 with a message (T43);
                   - src/standin_llm.py: the stand-in model. It is NOT a
                     language model: it writes the note with fixed rules, so
                     that the lab gives the same notes on every computer,
                     needs no internet and costs nothing;
                   - src/officer_note.py, src/guardrails.py,
                     src/eval_note.py and src/llm_cost.py: the note, the
                     guardrails, the evaluation and the cost report;
                   - tests/test_guardrails.py and tests/test_officer_note.py:
                     the 8 tests of the feature (5 and 3);
                   - reports/llm_feature_card.md: the LLM feature card of
                     the test computer (the card of T45, Section 6).
                   Copy all the new files except the card in Part A, and
                   the card in Part G, where you check every row against
                   your own outputs.
                   As in the Week 14 lab14_project, the workflow is in the
                   hidden folder .github, and .gitignore and .dockerignore
                   are named gitignore.txt and dockerignore.txt. The lab
                   needs no new library: PyYAML, requests and MLflow are in
                   the lock file.

                   With the data file in data/raw/, in the Lab 3
                   environment (Python 3.12):
                     cd lab15_project
                     python -m pytest --ignore=tests/test_model.py --ignore=tests/test_export.py
                   ends with "36 passed" (the 28 tests of Week 14 and the 8
                   tests of this lab).
