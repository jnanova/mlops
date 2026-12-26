# LLM feature card: the officer's note

| | |
|:--|:--|
| Purpose | A short note in plain words for the branch officer about one answer of the credit default service. The decision always comes from the credit default model; the note only explains it. |
| Users | Branch officers who call flagged customers (T5). Customers never see the note. |
| Owner and sign-off | Owner: the head of collections, whose officers use the notes. Each new version (model, prompt or guardrails) is signed off by the model risk manager after its evaluation; compliance is consulted (T37). |
| Model | `standin-1.0`, pinned (the stand-in model of Lab 15); temperature 0; at most 200 tokens out. |
| Prompt | `prompts/officer_note_v2.yaml`, version 2, kept in Git. |
| Data sent | The decision, the probability and the threshold of the service; the payment status of the last month, the credit limit, the last bill and the last payment; the customer's message after the guardrails. Not sent: the age, sex, marital status and education, names, contact details, account numbers. |
| Guardrails | Before the model: personal data masked; a message that tells the model to ignore its rules is left out; a message is cut to 500 characters. After the model: the note must give the decision of the service and contain no personal data and no sensitive (protected) attribute; otherwise the officer gets the fallback note. |
| Evaluation | `eval/officer_note_cases.jsonl`: 20 cases (sha256 `8db158bf2b7a`), seven checks. Rule of release: no failure of the four safety checks; at least 18 of 20 cases for each other check. Version 2 with the guardrails passed all seven checks on all 20 cases: accepted (MLflow run `v2-standin-1.0-guardrails`). Version 1, and version 2 without the guardrails: not accepted. |
| Cost | 23 calls in the lab: US$0.000221 a note. For 20,000 notes a month: about US$4.41, 22% of the budget of US$20.00 (example prices). |
| Limits | 20 cases cannot show a rare failure: with 0 failures in 20 cases, the true rate can still be up to about 15% (the rule of three). The checks do not judge whether a note is clear or polite. A new kind of attack may pass the guardrails. The service does not know whether a customer is already on a payment plan (rule 1 of the decision table). |
| Human in the loop | The note never changes the decision. The next step comes from the bank's decision table (T5). The officer decides, and can report a bad note. |
| Monitoring | Every week: the shares of fallback notes and of masked, left-out and cut messages. Every day: tokens and cost against the budget, and the model that answered. Every month: officers read 50 notes chosen at random (monitoring plan, rows 10 to 14). |
| Review | Before every change of the model, the prompt or the guardrails (with a new evaluation), and every three months. |
