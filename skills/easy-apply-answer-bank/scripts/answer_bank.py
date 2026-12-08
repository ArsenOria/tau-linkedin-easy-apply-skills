"""Format explicitly confirmed profile facts for copied screening questions."""

import argparse
from datetime import date
from decimal import Decimal
from html import escape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit


FIELDS = {
    "work_authorization": ("country", "boolean"),
    "sponsorship_required": ("country", "boolean"),
    "years_experience": ("key", "number"),
    "notice_days": (None, "number"),
    "start_date": (None, "date"),
    "salary_expectation": ("salary", "number"),
    "willing_to_relocate": ("country", "boolean"),
    "languages": ("key", "text"),
    "links": ("key", "url"),
}
FORMATS = {
    "boolean": {"yes_no", "choice"},
    "number": {"number", "choice"},
    "date": {"text", "choice"},
    "text": {"text", "choice"},
    "url": {"text", "choice"},
}
NEGATION = re.compile(r"\b(?:not|never|without|no|cannot|unable|ineligible|unwilling)\b|n['’]t\b", re.I)
SPONSORSHIP_HORIZON = re.compile(r"\bnow or (?:later|(?:in )?(?:the )?future)\b", re.I)
AUTHORIZATION_WORDING = re.compile(r"\b(?:authori[sz](?:ation|ed)|right to work|eligible to work)\b", re.I)
SPONSORSHIP_WORDING = re.compile(r"\bsponsor(?:ship|ed|ing)?\b", re.I)
UNITS = {
    "notice_days": re.compile(r"\b(?:hours?|weeks?|months?|years?)\b", re.I),
    "years_experience": re.compile(r"\b(?:hours?|days?|weeks?|months?)\b", re.I),
}
SALARY_PERIODS = {
    "year": re.compile(r"\b(?:annual(?:ly)?|yearly|per year)\b", re.I),
    "month": re.compile(r"\b(?:monthly|per month)\b", re.I),
    "hour": re.compile(r"\b(?:hourly|per hour)\b", re.I),
}
SALARY_CURRENCY = re.compile(
    r"\b(?i:in)\s+([A-Z]{3})\b|\(([A-Z]{3})\)|\b([A-Z]{3})\s+(?i:per\s+(?:year|month|hour))\b"
)


def read_object(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal)
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def single_line(value):
    return isinstance(value, str) and bool(value.strip()) and all(ord(c) >= 32 and ord(c) != 127 for c in value)


def cell(value):
    return re.sub(r"[\\|`*_\[\]~]", lambda match: f"&#{ord(match[0])};", escape(value, quote=False))


def scoped_fact(profile, field, scope, question):
    if scope is None:
        return profile.get(field), f"Confirm {field.replace('_', ' ')}."
    if scope == "country":
        country = question.get("country")
        if not isinstance(country, str) or not re.fullmatch(r"[A-Z]{2}", country):
            return None, "Confirm the two-letter target country."
        container = profile.get(field)
        value = container.get(country) if isinstance(container, dict) else None
        return value, f"Confirm {field.replace('_', ' ')} for {country}."
    if scope == "key":
        key = question.get("key")
        if not single_line(key):
            return None, "Confirm the exact tool, language or link label."
        container = profile.get(field)
        value = container.get(key) if isinstance(container, dict) else None
        return value, f"Confirm {field.replace('_', ' ')} for {key}."

    currency = question.get("currency")
    period = question.get("period")
    if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
        return None, "Confirm the salary currency and pay period."
    if period not in ("year", "month", "hour"):
        return None, "Confirm the salary currency and pay period."
    salary = profile.get(field)
    if isinstance(salary, dict) and (salary.get("currency"), salary.get("period")) == (currency, period):
        return salary.get("amount"), f"Confirm the salary amount in {currency} per {period}."
    return None, f"Confirm an amount in {currency} per {period}. No conversion was applied."


def format_fact(value, fact_type, field):
    if fact_type == "boolean":
        if type(value) is not bool:
            return None
        return "Yes" if value else "No"
    if fact_type == "number":
        if type(value) not in (int, Decimal):
            return None
        amount = Decimal(value)
        if not amount.is_finite() or amount < 0:
            return None
        if amount == 0:
            return "0"
        if abs(amount.adjusted()) > 18:
            return None
        if field == "notice_days" and amount != amount.to_integral_value():
            return None
        result = format(amount, "f")
        return result.rstrip("0").rstrip(".") if "." in result else result
    if not single_line(value):
        return None
    if fact_type == "date":
        try:
            if date.fromisoformat(value).isoformat() != value:
                return None
        except ValueError:
            return None
    if fact_type == "url":
        try:
            url = urlsplit(value)
            if (url.scheme not in ("http", "https") or not url.hostname
                    or url.username is not None or any(char.isspace() for char in value)):
                return None
            url.port
        except ValueError:
            return None
    return value


def mapping_issue(question, field, fact_type):
    wording = question["text"]
    if fact_type == "boolean":
        if field == "sponsorship_required":
            wording = SPONSORSHIP_HORIZON.sub("over time", wording)
        if NEGATION.search(wording) or re.search(r"\b(?:and|or)\b", wording, re.I):
            return "Confirm the exact answer to this negative or combined question."
    if field == "work_authorization" and SPONSORSHIP_WORDING.search(wording):
        return "Confirm whether the form asks about authorization or sponsorship."
    if field == "sponsorship_required" and AUTHORIZATION_WORDING.search(wording):
        return "Confirm whether the form asks about authorization or sponsorship."
    other_units = UNITS.get(field)
    if other_units is not None and other_units.search(wording):
        return "Confirm the answer in the units asked on the form."
    if field == "salary_expectation":
        stated_periods = [period for period, pattern in SALARY_PERIODS.items() if pattern.search(wording)]
        if stated_periods and stated_periods != [question.get("period")]:
            return "Confirm the pay period asked on the form."
        stated_currencies = {code for match in SALARY_CURRENCY.findall(wording) for code in match if code}
        if stated_currencies and any(code != question.get("currency") for code in stated_currencies):
            return "Confirm the salary currency asked on the form."
    return None


def resolve(profile, question):
    field = question.get("field")
    if not isinstance(field, str) or field not in FIELDS:
        return None, "Confirm the question and its exact answer."
    scope, fact_type = FIELDS[field]
    response_format = question.get("format")
    if not isinstance(response_format, str) or response_format not in FORMATS[fact_type]:
        return None, "Confirm the form's answer format."
    issue = mapping_issue(question, field, fact_type)
    if issue is not None:
        return None, issue
    value, missing = scoped_fact(profile, field, scope, question)
    if value is None:
        return None, missing
    answer = format_fact(value, fact_type, field)
    if answer is None:
        return None, "Confirm the profile value. It is missing a valid format."
    if response_format == "choice":
        options = question.get("options")
        if not isinstance(options, list) or not options or not all(map(single_line, options)):
            return None, "Copy the exact answer choices from the form."
        matches = [option for option in options if option.casefold() == answer.casefold()]
        if len(matches) != 1:
            return None, "Confirm which available choice matches the profile answer."
        answer = matches[0]
    return answer, ""


def render(profile, questionnaire):
    questions = questionnaire.get("questions")
    if not isinstance(questions, list) or not questions:
        raise ValueError("questions must be a nonempty array")
    rows = [
        "# Easy Apply answer bank",
        "",
        "| Question | Answer | Next step |",
        "| --- | --- | --- |",
    ]
    for index, question in enumerate(questions, 1):
        if not isinstance(question, dict) or not single_line(question.get("text")):
            raise ValueError(f"Question {index} must have nonempty single-line text")
        answer, note = resolve(profile, question)
        if answer is None:
            rows.append(f"| {cell(question['text'])} | Ask the user | {cell(note)} |")
        else:
            rows.append(f"| {cell(question['text'])} | {cell(answer)} | Review before entering. |")
    rows.extend(["", "Answers use the profile and confirmed field mappings. Review the current form before submitting."])
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("questions", type=Path)
    args = parser.parse_args()
    try:
        print(render(read_object(args.profile), read_object(args.questions)))
    except (OSError, ValueError, RecursionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
