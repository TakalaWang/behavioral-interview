#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
record-interview.py — Build and validate interview records from structured input.

This script helps agents build well-formed JSON interview records that can be
passed to generate-report.py. It validates structure, flags missing fields,
and can merge partial records.

Usage:
    # Validate an existing record
    uv run scripts/record-interview.py --validate interview.json

    # Create a new empty record skeleton
    uv run scripts/record-interview.py --new --candidate "Jane Doe" --role "SWE" \\
        --interviewer "John" --output interview.json

    # Add a response to an existing record
    uv run scripts/record-interview.py --add-response \\
        --input interview.json \\
        --question "Tell me about..." --competency "ownership" \\
        --score 4 --star "1111" \\
        --summary "Described leading a migration" \\
        --notes "Strong personal ownership"

STAR encoding: 4-char string of 1/0 for situation/task/action/result
    "1111" = all present
    "1101" = situation, task, and result present; action missing

Exit codes:
    0 - Success
    1 - Invalid arguments
    2 - Validation failure
"""

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

# ISO 8601 date format: YYYY-MM-DD
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

REQUIRED_RECORD_FIELDS = ["candidate", "role", "interviewer", "date", "responses"]
REQUIRED_RESPONSE_FIELDS = ["question", "competency", "score"]
OPTIONAL_RESPONSE_FIELDS = ["star", "summary", "quote", "notes"]

# Canonical seniority levels — must match generate-questions.py --level choices
VALID_LEVELS = {"junior", "mid", "senior", "staff", "manager", "director", "vp"}


def validate_date(value) -> str | None:
    """Check a date value for ISO 8601 YYYY-MM-DD format + calendar validity.

    Returns None if valid, or an error message string (without any field-name
    prefix) if invalid. Used by both --validate (post-hoc) and --new (at
    creation) so both paths stay consistent.
    """
    if not isinstance(value, str) or not DATE_RE.match(value):
        return (
            f"must be ISO 8601 format YYYY-MM-DD (e.g. 2026-04-13), "
            f"got: {value!r}"
        )
    try:
        date.fromisoformat(value)
    except ValueError as e:
        return f"{value!r} is not a real calendar date: {e}"
    return None


def validate(data: dict) -> list[str]:
    """Validate an interview record. Returns list of error messages."""
    errors = []

    for field in REQUIRED_RECORD_FIELDS:
        if field not in data:
            errors.append(f"Missing required top-level field: '{field}'")

    # Top-level string fields must actually be strings. Without this check
    # a record like {"candidate": 123} or {"role": null} silently passes
    # and flows into markdown/report outputs with wrong types.
    for field in ("candidate", "role", "interviewer"):
        if field in data and not isinstance(data[field], str):
            errors.append(
                f"'{field}' must be a string, got {type(data[field]).__name__}: {data[field]!r}"
            )
    # "level" is optional but if present must be one of the 7 canonical
    # seniority levels used by generate-questions.py. Keeps the two scripts
    # in sync — a record with "level": "MADE_UP_LEVEL" would otherwise
    # silently flow through into reports with garbled seniority display.
    if "level" in data:
        if not isinstance(data["level"], str):
            errors.append(
                f"'level' must be a string, got {type(data['level']).__name__}: {data['level']!r}"
            )
        elif data["level"] not in VALID_LEVELS:
            errors.append(
                f"'level' must be one of {sorted(VALID_LEVELS)}, got: {data['level']!r}"
            )

    # Date must be ISO 8601 YYYY-MM-DD so downstream tools (generate-report,
    # export-markdown) render it consistently.
    if "date" in data:
        err = validate_date(data["date"])
        if err:
            errors.append(f"'date' {err}")

    if "responses" in data:
        if not isinstance(data["responses"], list):
            errors.append("'responses' must be an array")
        else:
            for i, r in enumerate(data["responses"]):
                if not isinstance(r, dict):
                    errors.append(f"Response {i}: must be an object")
                    continue
                for field in REQUIRED_RESPONSE_FIELDS:
                    if field not in r:
                        errors.append(f"Response {i}: missing '{field}'")
                # Per-response string fields must be strings.
                for field in ("question", "competency"):
                    if field in r and not isinstance(r[field], str):
                        errors.append(
                            f"Response {i}: '{field}' must be a string, "
                            f"got {type(r[field]).__name__}: {r[field]!r}"
                        )

                if "score" in r:
                    score = r["score"]
                    if not isinstance(score, (int, float)) or isinstance(score, bool):
                        errors.append(
                            f"Response {i}: 'score' must be a number 1-5, "
                            f"got {type(score).__name__}: {score!r}"
                        )
                    elif not (1 <= score <= 5):
                        errors.append(f"Response {i}: 'score' must be 1-5, got {score}")

                if "star" in r:
                    star = r["star"]
                    if not isinstance(star, dict):
                        errors.append(f"Response {i}: 'star' must be an object")
                    else:
                        for k in ["situation", "task", "action", "result"]:
                            if k not in star:
                                errors.append(f"Response {i}: star missing '{k}'")
                            elif not isinstance(star[k], bool):
                                errors.append(f"Response {i}: star.{k} must be boolean")

                # Optional text fields (summary, quote, notes) must also be
                # strings if present — they flow into markdown output.
                for field in ("summary", "quote", "notes"):
                    if field in r and not isinstance(r[field], str):
                        errors.append(
                            f"Response {i}: '{field}' must be a string, "
                            f"got {type(r[field]).__name__}: {r[field]!r}"
                        )

    return errors


def new_record(candidate: str, role: str, interviewer: str,
               level: str = "mid", date_str: str | None = None) -> dict:
    """Create a new empty record."""
    return {
        "candidate": candidate,
        "role": role,
        "level": level,
        "interviewer": interviewer,
        "date": date_str or date.today().isoformat(),
        "responses": [],
    }


def parse_star(star_str: str) -> dict:
    """Parse a 4-char binary string into STAR dict."""
    if len(star_str) != 4 or not all(c in "01" for c in star_str):
        raise ValueError("--star must be a 4-character string of 0/1, e.g. '1110'")
    keys = ["situation", "task", "action", "result"]
    return {k: (c == "1") for k, c in zip(keys, star_str)}


def add_response(data: dict, question: str, competency: str, score: int,
                 star: dict | None = None, summary: str = "",
                 quote: str = "", notes: str = "") -> dict:
    """Add a response to an interview record."""
    response = {
        "question": question,
        "competency": competency,
        "score": score,
    }
    if star:
        response["star"] = star
    if summary:
        response["summary"] = summary
    if quote:
        response["quote"] = quote
    if notes:
        response["notes"] = notes

    if "responses" not in data:
        data["responses"] = []
    data["responses"].append(response)
    return data


def export_markdown(data: dict) -> str:
    """Render a JSON record as a human-readable markdown document matching
    assets/interview-record-template.md structure.

    Used by --export-markdown for sharing records with non-technical
    reviewers, archiving, or printing. The reverse direction (markdown
    → JSON) is intentionally NOT supported — parsing free-form markdown
    is fragile; keep the JSON as the source of truth.
    """
    out = []
    out.append("# Interview Record\n")
    out.append("## Session Information")
    out.append(f"- **Candidate Name**: {data.get('candidate', 'N/A')}")
    out.append(f"- **Target Role**: {data.get('role', 'N/A')}")
    out.append(f"- **Seniority Level**: {data.get('level', 'N/A')}")
    out.append(f"- **Interviewer**: {data.get('interviewer', 'N/A')}")
    out.append(f"- **Date**: {data.get('date', 'N/A')}")
    out.append("")
    out.append("---\n")
    out.append("## Question Records")
    out.append("")

    responses = data.get("responses", [])
    for i, r in enumerate(responses, 1):
        out.append(f"### Q{i}: {r.get('question', '[no question]')}")
        out.append(f"**Competency**: {r.get('competency', 'N/A')}  ")
        out.append(f"**Score**: {r.get('score', 'N/A')} / 5")
        out.append("")

        summary = r.get("summary", "")
        if summary:
            out.append("**Candidate Response Summary**:")
            out.append(f"> {summary}")
            out.append("")

        star = r.get("star", {})
        if star:
            out.append("**STAR Assessment**:")
            out.append("| Element | Present |")
            out.append("|---|---|")
            for k in ["situation", "task", "action", "result"]:
                present = "✓" if star.get(k) else "✗"
                out.append(f"| {k.capitalize()} | {present} |")
            out.append("")

        quote = r.get("quote", "")
        if quote:
            out.append("**Notable Quote**:")
            out.append(f"> \"{quote}\"")
            out.append("")

        notes = r.get("notes", "")
        if notes:
            out.append(f"**Interviewer Notes**: {notes}")
            out.append("")

        out.append("---")
        out.append("")

    # Session summary at the end
    out.append("## Session Summary")
    out.append(f"**Questions Recorded**: {len(responses)}")
    if responses:
        scores = [r.get("score", 0) for r in responses if isinstance(r.get("score"), (int, float))]
        if scores:
            avg = sum(scores) / len(scores)
            out.append(f"**Average Score**: {avg:.2f} / 5.00")
    out.append("")
    out.append("*This is a human-readable export of a JSON interview record. "
               "For the authoritative version and for feeding into generate-report.py, "
               "use the original `.json` file.*")

    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(
        description="Build and validate interview records",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Start a new empty record for a candidate
  %(prog)s --new \\
      --candidate "Jane Doe" \\
      --role "Staff Backend Engineer" \\
      --interviewer "Alex Chen" \\
      --output jane-interview.json

  # Add a response to an existing record
  # STAR is a 4-char string of 0/1 for situation/task/action/result
  %(prog)s --add-response -i jane-interview.json \\
      --question "Tell me about a complex technical decision you made." \\
      --competency "technical-decision-making" \\
      --score 4 --star "1111" \\
      --summary "Evaluated 3 database options with POCs" \\
      --quote "I built a proof of concept for three options before recommending Postgres." \\
      --notes "Clear methodology, quantified impact"

  # Validate the record structure (run before generate-report.py)
  %(prog)s --validate jane-interview.json

  # Export a JSON record as human-readable markdown (for sharing/review)
  %(prog)s --export-markdown jane-interview.json --output jane-notes.md

STAR encoding:
  "1111" = all four elements present (situation/task/action/result)
  "1110" = missing result
  "1010" = only situation and action described

Workflow: --new → repeat --add-response → --validate → pass to generate-report.py
""",
    )
    parser.add_argument("--validate", metavar="FILE", help="Validate an existing record file")
    parser.add_argument("--new", action="store_true", help="Create a new empty record")
    parser.add_argument("--add-response", action="store_true", help="Add a response to an existing record")
    parser.add_argument("--export-markdown", metavar="FILE",
                        help="Read a JSON record from FILE and emit human-readable markdown. "
                             "Use --output to write the markdown to a file; default is stdout.")

    # Common fields
    parser.add_argument("--input", "-i", help="Input JSON file path (for --add-response)")
    parser.add_argument("--output", "-o", help="Output JSON file path (default: stdout)")

    # New record fields
    parser.add_argument("--candidate", help="Candidate name")
    parser.add_argument("--role", help="Target role/title")
    parser.add_argument(
        "--level",
        default="mid",
        choices=["junior", "mid", "senior", "staff", "manager", "director", "vp"],
        help="Seniority level (default: mid). Must match one of the 7 canonical levels "
             "used by scripts/generate-questions.py so the two scripts stay in sync.",
    )
    parser.add_argument("--interviewer", help="Interviewer name")
    parser.add_argument("--date", help="Interview date YYYY-MM-DD (default: today)")

    # Response fields
    parser.add_argument("--question", help="Question text")
    parser.add_argument("--competency", help="Competency being evaluated")
    parser.add_argument("--score", type=int, help="Score 1-5")
    parser.add_argument("--star", help="STAR presence as 4-char string '1111'")
    parser.add_argument("--summary", default="", help="Response summary")
    parser.add_argument("--quote", default="", help="Verbatim quote from candidate")
    parser.add_argument("--notes", default="", help="Interviewer notes")

    args = parser.parse_args()

    if args.export_markdown:
        path = Path(args.export_markdown)
        if not path.exists():
            print(f"Error: file not found: {args.export_markdown}", file=sys.stderr)
            return 1
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"Error: invalid JSON: {e}", file=sys.stderr)
            return 2
        errors = validate(data)
        if errors:
            print("Warning: record has validation issues (exporting anyway):", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
        md = export_markdown(data)
        if args.output:
            try:
                Path(args.output).write_text(md, encoding="utf-8")
            except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
                print(f"Error writing --output {args.output}: {e}", file=sys.stderr)
                return 1
            print(f"Markdown written to {args.output}", file=sys.stderr)
        else:
            print(md)
        return 0

    if args.validate:
        path = Path(args.validate)
        if not path.exists():
            print(f"Error: file not found: {args.validate}", file=sys.stderr)
            return 1
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"Error: invalid JSON: {e}", file=sys.stderr)
            return 2
        errors = validate(data)
        if errors:
            print("Validation FAILED:", file=sys.stderr)
            for e in errors:
                print(f"  - {e}", file=sys.stderr)
            return 2
        print(f"Validation PASSED: {len(data.get('responses', []))} responses", file=sys.stderr)
        return 0

    if args.new:
        if not args.candidate or not args.role or not args.interviewer:
            print("Error: --new requires --candidate, --role, and --interviewer", file=sys.stderr)
            return 1
        # Validate --date at creation time (same check as --validate runs
        # post-hoc) so bad dates never get written to disk.
        if args.date:
            err = validate_date(args.date)
            if err:
                print(f"Error: --date {err}", file=sys.stderr)
                return 1
        data = new_record(args.candidate, args.role, args.interviewer, args.level, args.date)
        output = json.dumps(data, indent=2, ensure_ascii=False)
        if args.output:
            try:
                Path(args.output).write_text(output, encoding="utf-8")
            except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
                print(f"Error writing --output {args.output}: {e}", file=sys.stderr)
                return 1
            print(f"New record written to {args.output}", file=sys.stderr)
        else:
            print(output)
        return 0

    if args.add_response:
        if not args.input:
            print("Error: --add-response requires --input", file=sys.stderr)
            return 1
        if not args.question or not args.competency or args.score is None:
            print("Error: --add-response requires --question, --competency, --score", file=sys.stderr)
            return 1
        if not (1 <= args.score <= 5):
            print("Error: --score must be 1-5", file=sys.stderr)
            return 1

        path = Path(args.input)
        if not path.exists():
            print(f"Error: input not found: {args.input}", file=sys.stderr)
            return 1
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"Error: invalid JSON in {args.input}: {e}", file=sys.stderr)
            return 2

        # Validate the loaded file BEFORE modifying it. Appending to an
        # already-corrupt record would silently preserve the corruption.
        # Fail loudly so the user knows to fix the file first.
        existing_errors = validate(data)
        if existing_errors:
            print(
                f"Error: input file {args.input} has pre-existing validation issues. "
                f"Fix them first, or re-create with --new.",
                file=sys.stderr,
            )
            for err in existing_errors:
                print(f"  - {err}", file=sys.stderr)
            return 2

        star = None
        if args.star:
            try:
                star = parse_star(args.star)
            except ValueError as e:
                print(f"Error: {e}", file=sys.stderr)
                return 1

        data = add_response(data, args.question, args.competency, args.score,
                           star=star, summary=args.summary, quote=args.quote, notes=args.notes)

        output = json.dumps(data, indent=2, ensure_ascii=False)
        out_path = args.output or args.input
        try:
            Path(out_path).write_text(output, encoding="utf-8")
        except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
            print(f"Error writing {out_path}: {e}", file=sys.stderr)
            return 1
        print(f"Response added. Record has {len(data['responses'])} responses.", file=sys.stderr)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
