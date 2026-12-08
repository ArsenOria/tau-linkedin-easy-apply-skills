"""Review local profile and resume metadata against a copied form checklist."""

import argparse
from html import escape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit


CHECKS = {
    "resume": "Resume",
    "phone": "Phone",
    "email": "Email",
    "headline": "Headline",
    "location": "Location",
    "work_authorization": "Work authorization",
    "sponsorship_required": "Sponsorship",
    "portfolio": "Portfolio",
}


def read_object(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object")
    return value


def single_line(value):
    return isinstance(value, str) and bool(value.strip()) and all(ord(c) >= 32 and ord(c) != 127 for c in value)


def cell(value):
    return re.sub(r"[\\|`*_\[\]~]", lambda match: f"&#{ord(match[0])};", escape(value, quote=False))


def resume_note(value):
    if not isinstance(value, dict) or not single_line(value.get("filename")):
        return "Add the resume filename and size."
    filename = value["filename"]
    if "/" in filename or "\\" in filename:
        return "Record the filename without a local path."
    if Path(filename).suffix.lower() not in (".pdf", ".doc", ".docx"):
        return "Check file format. LinkedIn lists Word and PDF."
    size = value.get("size_bytes")
    if type(size) is not int or size <= 0:
        return "Confirm the resume size in bytes."
    if size >= 2_000_000:
        return "Review size. LinkedIn recommends under 2 MB. Check the form."
    return None


def portfolio_ok(value):
    if not single_line(value) or any(char.isspace() for char in value):
        return False
    try:
        url = urlsplit(value)
        url.port
    except ValueError:
        return False
    return url.scheme in ("https", "http") and bool(url.hostname) and url.username is None


def check(profile, field, country):
    if field == "resume":
        return resume_note(profile.get(field))
    if field in ("work_authorization", "sponsorship_required"):
        facts = profile.get(field)
        if country is None:
            return "Confirm the job country before checking this field."
        if not isinstance(facts, dict) or type(facts.get(country)) is not bool:
            return f"Confirm the answer for {country}."
        return None
    if field == "portfolio":
        links = profile.get("links")
        if not isinstance(links, dict) or not portfolio_ok(links.get("portfolio")):
            return "Confirm a complete HTTP or HTTPS portfolio URL."
        return None
    value = profile.get(field)
    if not single_line(value):
        return f"Add or confirm {CHECKS[field].lower()}."
    if field == "email" and not re.fullmatch(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+", value):
        return "Review the email format."
    if field == "phone":
        if not re.fullmatch(r"\+?[0-9][0-9 ().-]*|\([0-9]+\)[0-9 ().-]+", value):
            return "Review the phone format and country code."
        if len(re.sub(r"[^0-9]", "", value)) < 4:
            return "Review the phone format and country code."
    return None


def required_fields(form):
    fields = form.get("required_fields", [])
    if not isinstance(fields, list) or not all(map(single_line, fields)):
        raise ValueError("required_fields must be an array of nonempty single-line strings")
    return list(dict.fromkeys(fields))


def render(profile, form):
    required = required_fields(form)
    country = form.get("country")
    if country is not None and (not isinstance(country, str) or not re.fullmatch(r"[A-Z]{2}", country)):
        raise ValueError("country must be a two-letter uppercase code")
    fields = [*required, *(field for field in CHECKS if field not in required)]
    rows = [
        "# Easy Apply readiness",
        "",
        "| Priority | Field | Status | Next step |",
        "| --- | --- | --- | --- |",
    ]
    for field in fields:
        priority = "Required" if field in required else "Optional"
        if field in CHECKS:
            note = check(profile, field, country)
        else:
            note = "Check this required field on the current form."
        status = "Review" if note else "Present"
        rows.append(f"| {priority} | {cell(CHECKS.get(field, field))} | {status} | {note or 'Confirm on the form.'} |")
    rows.extend(["", "Required means listed in your form checklist. Present means supplied metadata passed this local check."])
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("form", type=Path)
    args = parser.parse_args()
    try:
        print(render(read_object(args.profile), read_object(args.form)))
    except (OSError, ValueError, RecursionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
