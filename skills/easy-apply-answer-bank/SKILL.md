---
name: easy-apply-answer-bank
description: Prepare truthful answers to copied LinkedIn Easy Apply screening questions using a local profile. Check formats and flag missing facts for the applicant.
---

# Easy Apply answer bank

Use this skill before entering screening answers in a LinkedIn Easy Apply form.

1. Ask for the profile and the copied questions, including the target country, wording, units and any choice labels.
2. Use [the input guide](references/input-guide.md) to prepare the questionnaire. Confirm every mapping against the copied text, including the field, scope, polarity and answer format. For mixed, negated or ambiguous prompts, omit the field and preserve the original question for the applicant. Keep work authorization and sponsorship separate.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/easy-apply-answer-bank/scripts/answer_bank.py" profile.json screening-questions.json`. For an individually uploaded skill, locate `scripts/answer_bank.py` beside this file.
4. Return the report and ask only for facts marked **Ask the user**. Use explicit applicant-confirmed facts for any rerun. The applicant enters answers and reviews the current form before submission.
