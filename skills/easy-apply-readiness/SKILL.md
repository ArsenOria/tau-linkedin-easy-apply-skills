---
name: easy-apply-readiness
description: Check LinkedIn Easy Apply readiness from a local profile, resume metadata and copied required fields. Prioritize missing contact details, documents and applicant answers.
---

# Easy Apply readiness

Use this skill to prepare a profile and resume for a LinkedIn Easy Apply form.

1. Ask for the local profile, resume filename and size, and the fields explicitly marked required in the copied form. If a form is unavailable, the checklist can be empty. Treat the results as preparation items.
2. Use [the input guide](references/input-guide.md) to record the job country and map known fields. Retain any other required field names for manual review.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/easy-apply-readiness/scripts/check_readiness.py" profile.json form-checklist.json`. For an individually uploaded skill, locate `scripts/check_readiness.py` beside this file.
4. Return the report. Resolve flagged required items first. Ask the applicant to confirm the actual form and resume file before they submit.
