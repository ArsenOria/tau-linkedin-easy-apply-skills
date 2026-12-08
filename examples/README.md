# LinkedIn Easy Apply examples

The examples use a fictional data analyst profile, invented form fields and a sample portfolio URL. The resume entry supplies metadata for the checklist. Example employers in the GIF appear for illustration and are not Tau customers.

| Workflow | Inputs | Exact output | Claude Code run |
| --- | --- | --- | --- |
| Answer bank | [Profile](profile.json) and [screening questions](screening-questions.json) | [Screening answers](screening-answers.md) | [Raw answer](real-run-easy-apply-answer-bank.md) |
| Readiness | [Profile](profile.json) and [form checklist](form-checklist.json) | [Readiness report](readiness-report.md) | [Raw answer](real-run-easy-apply-readiness.md) |

From the repository root, run:

```sh
python3 skills/easy-apply-answer-bank/scripts/answer_bank.py examples/profile.json examples/screening-questions.json
python3 skills/easy-apply-readiness/scripts/check_readiness.py examples/profile.json examples/form-checklist.json
```

The answer bank keeps separate country facts for work authorization and sponsorship, and asks the user about Canada because the profile has no Canada authorization fact. The readiness report prioritizes the missing phone number because it appears in the supplied form checklist. Compare both reports with the current form before submitting.
