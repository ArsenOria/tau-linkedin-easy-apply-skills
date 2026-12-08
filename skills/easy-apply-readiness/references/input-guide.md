# Readiness checklist inputs

Provide a UTF-8 JSON profile and a separate form checklist with the job's `country` and `required_fields`. Leave `required_fields` empty if you have no form. The script checks required fields first and treats the remaining built-in fields as preparation items.

| Field key | Input in profile |
| --- | --- |
| `resume` | Object with `filename` and integer `size_bytes`. Report metadata for the exact file you plan to upload. |
| `phone`, `email` | Contact strings. The script does a basic format check without repeating the values in the report. |
| `headline`, `location` | Nonempty strings. Use your actual headline and location. |
| `work_authorization`, `sponsorship_required` | Separate Boolean objects keyed by two-letter uppercase country codes, such as `{"US": true}`. A confirmed `false` is a supplied answer. |
| `portfolio` | HTTP or HTTPS URL stored as `links.portfolio`. |

```json
{
  "country": "US",
  "required_fields": ["email", "phone", "work_authorization", "custom applicant declaration"]
}
```

Copy each required field from the form and map known fields to the keys listed above. Unknown names are kept in the report for manual review. A present contact field does not establish that it is reachable. A present resume means the supplied filename and size passed the local metadata checks. Open the file yourself and confirm what the form accepts.

LinkedIn's resume instructions list Word and PDF, recommend a file under 2 MB, and show that the resume can be optional in the described signed-in flow. The report flags size and format for review and uses your copied checklist to assign priority. [LinkedIn resume uploads](https://www.linkedin.com/help/lms/answer/a510363), [LinkedIn application process](https://www.linkedin.com/help/linkedin/answer/a512388/applying-for-jobs-on-linkedin)
