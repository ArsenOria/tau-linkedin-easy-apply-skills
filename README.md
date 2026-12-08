<p align="center">
  <a href="https://get-tau.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Tau" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Tau - LinkedIn Easy Apply Claude Skills</h1>

<p align="center">Prepare screening answers and check required Easy Apply fields with open-source Claude skills from <a href="https://get-tau.com">Tau</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-tau-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://get-tau.com"><img alt="Tau" src="https://img.shields.io/badge/Tau-6d5dfb"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="Two Claude skills prepare answers and flag missing required fields. An illustrated Tau Pro workflow shows Easy Apply jobs reviewed and submitted with approval."></p>

| Capability | Without <a href="https://get-tau.com">Tau</a> | With <a href="https://get-tau.com">Tau</a> |
| --- | :---: | :---: |
| Prepare local screening answers from confirmed profile facts | ✅ | ✅ |
| Prioritize missing items from a copied form checklist | ✅ | ✅ |
| Fill LinkedIn Easy Apply forms with resume facts and previous answers | ❌ | ✅ |
| Submit approved Easy Apply applications from your LinkedIn account | ❌ | ✅ |
| Auto-submit matching LinkedIn Easy Apply applications (Pro and Max) | ❌ | ✅ |

Use the two local skills with or without a Tau subscription. The skills organize the facts and checklist you supply. Tau separately finds matching Easy Apply jobs, prepares the forms and submits applications from your LinkedIn account according to your approvals or Autopilot settings. [Connect Tau](https://get-tau.com/pricing)

**Without the skill.** Read the employer&#x27;s current form, verify the wording and answer choices, and gather your resume metadata, contact details and confirmed screening facts before you apply.

**Subscription.** Starter ($49/month) supports up to 5 applications a day and 100 a month. Pro ($99/month) supports up to 10 a day and 300 a month and adds an optional tailored resume per application. You can enable Autopilot on Pro or Max to auto-submit LinkedIn Easy Apply applications that meet your minimum match score within your plan limit. Max ($199/month) includes Pro features, supports up to 15 applications a day and adds messages to hiring managers. The 5-day free trial requires a card and allows up to 5 applications a day. You approve each application by default.

**Connected source.** The package reads JSON files you supply. Tau connects separately to your LinkedIn account. The skills have no API or MCP connection to Tau.

## Overview

Review your profile and the copied form details before entering an Easy Apply application. The same profile can supply facts to both skills.

- [Easy Apply Answer Bank](skills/easy-apply-answer-bank/SKILL.md) formats a confirmed fact for each matched screening question and flags items that need your answer.
- [Easy Apply Readiness](skills/easy-apply-readiness/SKILL.md) lists unresolved fields from the supplied form ahead of other preparation items.

## Quick start

### Prepare a screening answer and spot a missing required field

Run these commands from the repository root with Python 3.9 or later.

```sh
python3 skills/easy-apply-answer-bank/scripts/answer_bank.py examples/profile.json examples/screening-questions.json
python3 skills/easy-apply-readiness/scripts/check_readiness.py examples/profile.json examples/form-checklist.json
```

The [answer bank](examples/screening-answers.md) returns four years of SQL and asks for the missing Canada authorization fact. The [readiness report](examples/readiness-report.md) flags the missing required phone number and shows the resume as optional in this example form.

### Run the installed audit

Copy [the profile](examples/profile.json), [questions](examples/screening-questions.json) and [checklist](examples/form-checklist.json) into a working directory, then open Claude Code there.

> Use the easy-apply-answer-bank skill with profile.json and screening-questions.json. Return the complete Markdown report.

> Use the easy-apply-readiness skill with profile.json and form-checklist.json. Return the complete Markdown report.

Compare the results with the [examples and recorded Claude Code responses](examples/README.md).

## Install

### Install from an extracted copy

Download or clone this repository. Add the repository root as a local marketplace, then install the plugin. See the [example inputs and installed runs](examples/README.md).

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install tau-linkedin-easy-apply@tau-linkedin-easy-apply
```

### Install from GitHub

Run these at the Claude Code prompt. The marketplace adds both skills under one plugin.

```text
/plugin marketplace add ArsenOria/tau-linkedin-easy-apply-skills
/plugin install tau-linkedin-easy-apply@tau-linkedin-easy-apply
```

**Portable skill package.** For a client supporting individual skill uploads, zip one skill folder with this repository's LICENSE and NOTICE. Keep its SKILL.md, scripts and references together.

<details>
<summary>Update the skills</summary>

Pull the latest commit (or re-download), then refresh the marketplace and rerun the quick start to confirm the output still matches the examples.

```sh
claude plugin marketplace update tau-linkedin-easy-apply
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [Easy Apply Answer Bank](skills/easy-apply-answer-bank/SKILL.md) | Which of these screening questions can I answer using my profile? | Answers in the form&#x27;s format plus specific facts to confirm. |
| [Easy Apply Readiness](skills/easy-apply-readiness/SKILL.md) | What required items am I missing from this Easy Apply form? | A checklist ordered by the form&#x27;s requirements, with next steps. |

## What to export

| Task | Report or file |
| --- | --- |
| Reuse verified application facts | [Local profile with screening facts, contact details and resume metadata](examples/profile.json) |
| Prepare screening responses | [Exact copied questions, verified field mappings and form choices](examples/screening-questions.json) |
| Check application readiness | [Target country and the form&#x27;s required-field checklist](examples/form-checklist.json) |

Use the current employer form. Double-check question wording and units before assigning a profile field. Record the filename and size of the resume you actually plan to upload.

## On your own or with <a href="https://get-tau.com">Tau</a>

**Local files.** Confirm profile facts with the applicant. Run the answer bank against the copied questions and the readiness check against the form checklist. Resolve items marked for review and enter the final answers on LinkedIn yourself.

**Tau connector.** Tau fills Easy Apply forms with facts from your resume and answers you have previously supplied. It asks for missing facts and waits for your response. By default it submits only after you approve. On Pro and Max you can turn on Autopilot to submit matches at or above the minimum score you set, within your plan's daily limit. [Tau Easy Apply automation](https://get-tau.com/linkedin-easy-apply-automation)

### Connect <a href="https://get-tau.com">Tau</a>

1. Choose a [Tau plan](https://get-tau.com/pricing) and connect your LinkedIn account in Tau.
2. Add your resume and review any screening questions Tau sends you.
3. Approve the matches you want Tau to submit, or set your Autopilot rules on Pro or Max.

See the [connection guide](connector/README.md) for what each workflow covers.

## Trust

The supplied scripts read local files and make no network requests. Keep actual profiles, contact details and resume metadata out of public issues. **LinkedIn disallows software that automates site activity. Using Tau involves automation and carries a risk that LinkedIn may restrict your account.** [LinkedIn Help](https://www.linkedin.com/help/linkedin/answer/a1341543)

See the [security policy](.github/SECURITY.md).

## Limits

Review every mapping and response against the current form. Employers choose their required fields and screening questions. File checks use the filename and size you supply. Confirm the file opens and that the form accepts it. LinkedIn sets its own Easy Apply activity limits in addition to the limits of a Tau plan.

## FAQ

<details>
<summary>What is LinkedIn Easy Apply?</summary>

Easy Apply keeps the application on LinkedIn. The Apply button can send you to an employer or third-party site. These skills prepare inputs for the Easy Apply form you supply.

</details>

<details>
<summary>Does Easy Apply on LinkedIn work?</summary>

Easy Apply submits your information to the employer through LinkedIn. Review the copied questions, match the role's requirements and confirm the application details before submitting. Employers make their own hiring decisions.

</details>

<details>
<summary>Can I apply for multiple jobs at once?</summary>

You can prepare a reusable profile for several separate applications. Actual questions and requirements can differ, so review each form before submitting. LinkedIn sets its own Easy Apply activity limits.

</details>

<details>
<summary>How do I answer LinkedIn Easy Apply screening questions?</summary>

Use your confirmed facts and the format shown on the form. Review authorization and sponsorship separately for the job country. If the supplied profile does not cover the question, confirm the answer before entering it.

</details>

<details>
<summary>Can Tau handle LinkedIn Easy Apply for me?</summary>

Tau can fill and submit matching Easy Apply applications from your LinkedIn account after approval. Pro and Max can auto-submit matches within plan limits when you enable Autopilot. LinkedIn disallows site automation, so using Tau may lead to account restrictions.

</details>

## Sponsor <a href="https://get-tau.com">Tau</a>

Tau maintains these MIT-licensed skills. You can support the project by starring it or reporting a reproducible example of a question or checklist item the skills handle poorly.

## Contributing

When reporting a problem, include a synthetic profile, copied question or checklist, plus the expected and actual output. Read the [verification guide](tests/README.md) for test commands.

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://get-tau.com">Tau</a> repositories

- [Tau Tailor Resume Skills](https://github.com/ArsenOria/tau-tailor-resume-skills) — Review resume evidence before using a tailored document.
- [Tau Direct Apply Skills](https://github.com/ArsenOria/tau-direct-apply-skills) — Find the employer&#x27;s application page when the posting points outside LinkedIn.
- [Tau Job Applications per Day Skills](https://github.com/ArsenOria/tau-job-applications-per-day-skills) — Plan a manageable application schedule.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://get-tau.com">Tau</a></p>
