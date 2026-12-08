# Answer bank inputs

Use one UTF-8 JSON object for the profile and a second with a `questions` array. The profile only needs facts you want to use. The skill accepts the same profile file as the readiness check.

| Profile field | Value | Question format and scope |
| --- | --- | --- |
| `work_authorization` | Object with two-letter uppercase country keys and Boolean values | `yes_no` or `choice` with `country`. An explicit answer about current legal work authorization. |
| `sponsorship_required` | Country-keyed Boolean object | `yes_no` or `choice` with `country`. The user must confirm the same time horizon as the question, including future sponsorship if asked. |
| `years_experience` | Object mapping exact tool labels to nonnegative numbers | `number` or `choice` with `key`. Decimal years remain decimal. |
| `notice_days` | Nonnegative integer | `number` or `choice`. For questions asking for days. |
| `start_date` | Date in `YYYY-MM-DD` | `text` or `choice`. For the earliest start date the applicant confirms. |
| `salary_expectation` | Object with numeric `amount`, uppercase three-letter `currency` and `period` of `year`, `month` or `hour` | `number` or `choice` with the matching currency and period. |
| `willing_to_relocate` | Country-keyed Boolean object | `yes_no` or `choice` with `country`. Check any city or timing qualifier separately. |
| `languages` | Object mapping language names to explicit levels | `text` or `choice` with `key`. |
| `links` | Object mapping labels such as `portfolio` to HTTP or HTTPS URLs | `text` or `choice` with `key`. |

Each question needs its exact copied `text`. For a direct factual match, confirm the field, scope, polarity and format against the copied wording. Add `field`, `format` and the matching scope from the table. Include `options` for `choice`. The script returns the unique choice that matches the fact, ignoring letter case.

Ranges, coded labels, minimum thresholds, different units and combined or conditional questions need the applicant's review. Omit `field` if you cannot confirm a direct match. The script preserves the copied wording and checks some clear conflicts, such as a negated Boolean question or a different stated pay period. Confirm every mapping before use. Treat a currency symbol as ambiguous until the applicant confirms the currency.

```json
{
  "questions": [
    {
      "text": "How many years have you worked with SQL?",
      "field": "years_experience",
      "key": "SQL",
      "format": "number"
    },
    {
      "text": "Do you have at least five years of commercial SQL experience?"
    }
  ]
}
```

On missing or incompatible input, the report marks **Ask the user**. Salary amounts, dates and proficiency are used as supplied. The script makes no conversions, submits no forms and reads only the two local files.

LinkedIn documents configurable screening questions, including authorization, sponsorship, work experience and skills. Use the actual employer form and keep authorization and sponsorship as separate facts. [LinkedIn screening questions](https://www.linkedin.com/help/learning/answer/a519651?lang=en-US), [LinkedIn work authorization questions](https://www.linkedin.com/help/linkedin/answer/a526248)
