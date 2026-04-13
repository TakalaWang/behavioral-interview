#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
conduct-interview.py — Drive a behavioral interview session one question
at a time, using a question bank as the source of truth and an interview
record JSON as the progress log.

This sits between generate-questions.py (Workflow 1 — bank creation) and
generate-report.py (Workflow 3 — analysis) as the Workflow 2 runner. It
does NOT try to be a TTY prompt; instead it exposes stateless commands
that an agent (or a human copying scores in) can call one at a time.

Usage:
    # 1. Start a session (creates the record if missing)
    uv run scripts/conduct-interview.py --start \\
        --bank examples/example-question-bank.md \\
        --record interview.json \\
        --candidate "Jane Doe" --role "Staff Backend Engineer" \\
        --interviewer "Alex Chen"

    # 2. Show the next unanswered question (with competency + probes)
    uv run scripts/conduct-interview.py --next \\
        --bank examples/example-question-bank.md \\
        --record interview.json

    # 3. Record a response and auto-advance
    uv run scripts/conduct-interview.py --respond \\
        --bank examples/example-question-bank.md \\
        --record interview.json \\
        --score 4 --star 1111 \\
        --summary "Candidate described a migration..." \\
        --quote "We rolled it back twice" \\
        --notes "Strong ownership, weak on quantification"

    # 4. Show progress
    uv run scripts/conduct-interview.py --status \\
        --bank examples/example-question-bank.md \\
        --record interview.json

    # 5. Full list with [X]/[ ] markers
    uv run scripts/conduct-interview.py --list \\
        --bank examples/example-question-bank.md \\
        --record interview.json

State model:
- The bank markdown file is parsed each call; it is the source of truth
  for question order and count.
- The record JSON accumulates responses; its length determines which bank
  question is "next". This means the tool is fully stateless — you can
  interrupt and resume safely.
- If the bank changes mid-interview, --status will report the discrepancy
  but will not destroy prior responses.

Exit codes:
    0 - Success
    1 - Invalid arguments, file not found, or parse error
    2 - Interview already complete (for --next/--respond)
"""

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path


COMPETENCY_HEADER_EN = "## Competency: "
COMPETENCY_HEADER_ZH = "## 職能: "
QUESTION_HEADER = re.compile(r"^### Q(\d+):\s*(.+)$")
PURPOSE_HEADER = re.compile(r"^\*\*(?:Purpose|目的)\*\*:\s*(.+)$")
LOOKFOR_HEADER = re.compile(r"^\*\*(?:Look For|觀察重點)\*\*:\s*(.+)$")
PROBES_HEADER = re.compile(r"^\*\*(?:Follow-Up Probes|追問題)\*\*:\s*$")
PROBE_LINE = re.compile(r"^\d+\.\s*(.+)$")


def parse_bank(path: Path) -> list[dict]:
    """Extract ordered questions from a generated question bank markdown file.

    Returns a list of dicts with keys: question, competency, q_number,
    look_for, probes. Works for both English and Traditional Chinese banks
    produced by generate-questions.py.
    """
    if not path.is_file():
        print(f"Error: bank file not found: {path}", file=sys.stderr)
        sys.exit(1)

    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"Error reading {path}: {e}", file=sys.stderr)
        sys.exit(1)

    questions: list[dict] = []
    current_comp: str | None = None
    current: dict | None = None
    in_probes = False

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith(COMPETENCY_HEADER_EN):
            current_comp = line[len(COMPETENCY_HEADER_EN):].strip()
            in_probes = False
            continue
        if line.startswith(COMPETENCY_HEADER_ZH):
            current_comp = line[len(COMPETENCY_HEADER_ZH):].strip()
            in_probes = False
            continue
        m = QUESTION_HEADER.match(line)
        if m:
            if current is not None:
                questions.append(current)
            current = {
                "q_number": int(m.group(1)),
                "question": m.group(2).strip(),
                "competency": current_comp or "unknown",
                "look_for": "",
                "probes": [],
            }
            in_probes = False
            continue
        if current is None:
            continue

        m = LOOKFOR_HEADER.match(line)
        if m:
            current["look_for"] = m.group(1).strip()
            in_probes = False
            continue

        if PROBES_HEADER.match(line):
            in_probes = True
            continue

        if in_probes:
            m = PROBE_LINE.match(line)
            if m:
                current["probes"].append(m.group(1).strip())
            elif line.strip() == "" or line.startswith("**"):
                in_probes = False

    if current is not None:
        questions.append(current)

    if not questions:
        print(
            f"Error: {path} contains no parseable questions. "
            f"Did you pass the right file? Expected markdown with "
            f"'### Q<n>: ...' headers.",
            file=sys.stderr,
        )
        sys.exit(1)

    return questions


def load_record(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: {path} is not valid JSON: {e}", file=sys.stderr)
        sys.exit(1)


def save_record(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
        f.write("\n")


def parse_star(star_str: str) -> dict:
    if len(star_str) != 4 or not all(c in "01" for c in star_str):
        print(
            f"Error: --star must be 4 chars of 0/1 (situation/task/action/result), "
            f"got: {star_str!r}",
            file=sys.stderr,
        )
        sys.exit(1)
    return {
        "situation": star_str[0] == "1",
        "task": star_str[1] == "1",
        "action": star_str[2] == "1",
        "result": star_str[3] == "1",
    }


def cmd_start(args, record: dict) -> int:
    if record:
        print(
            f"Warning: {args.record} already exists with "
            f"{len(record.get('responses', []))} responses. Not overwriting.",
            file=sys.stderr,
        )
        return 1

    bank = parse_bank(Path(args.bank))

    new_record = {
        "candidate": args.candidate,
        "role": args.role,
        "level": args.level or "mid",
        "interviewer": args.interviewer,
        "date": args.date or date.today().isoformat(),
        "responses": [],
    }
    save_record(Path(args.record), new_record)
    print(f"Session started. {len(bank)} questions in bank.")
    print(f"Record: {args.record}")
    print(f"Candidate: {args.candidate}")
    print(f"Interviewer: {args.interviewer}")
    print(f"Use --next to see the first question.")
    return 0


def cmd_next(args, record: dict) -> int:
    bank = parse_bank(Path(args.bank))
    responses = record.get("responses", [])
    answered = len(responses)
    total = len(bank)

    if answered >= total:
        print(f"Interview complete: {answered}/{total} questions answered.")
        print("Run --status for full progress, or generate-report.py for the analysis.")
        return 2

    q = bank[answered]
    print(f"=== Question {answered + 1} of {total} ===")
    print(f"Competency: {q['competency']}")
    print()
    print(f"Q{q['q_number']}: {q['question']}")
    if q.get("look_for"):
        print()
        print(f"Look for: {q['look_for']}")
    if q.get("probes"):
        print()
        print("Probes:")
        for i, probe in enumerate(q["probes"], start=1):
            print(f"  {i}. {probe}")
    return 0


def cmd_respond(args, record: dict) -> int:
    bank = parse_bank(Path(args.bank))
    responses = record.get("responses", [])
    answered = len(responses)
    total = len(bank)

    if answered >= total:
        print(f"Error: interview already complete ({answered}/{total})", file=sys.stderr)
        return 2

    q = bank[answered]
    star = parse_star(args.star) if args.star else None

    new_response = {
        "question": q["question"],
        "competency": q["competency"],
        "score": args.score,
    }
    if star is not None:
        new_response["star"] = star
    if args.summary:
        new_response["summary"] = args.summary
    if args.quote:
        new_response["quote"] = args.quote
    if args.notes:
        new_response["notes"] = args.notes

    responses.append(new_response)
    record["responses"] = responses
    save_record(Path(args.record), record)

    print(f"Recorded response {answered + 1}/{total} for {q['competency']}.")
    remaining = total - (answered + 1)
    if remaining > 0:
        next_q = bank[answered + 1]
        print(f"Next up: {next_q['competency']} (Q{next_q['q_number']})")
    else:
        print("Interview complete. Run generate-report.py to produce the analysis.")
    return 0


def cmd_status(args, record: dict) -> int:
    bank = parse_bank(Path(args.bank))
    responses = record.get("responses", [])
    answered = len(responses)
    total = len(bank)

    print(f"Candidate:   {record.get('candidate', 'N/A')}")
    print(f"Role:        {record.get('role', 'N/A')}")
    print(f"Interviewer: {record.get('interviewer', 'N/A')}")
    print(f"Progress:    {answered}/{total} ({answered * 100 // total if total else 0}%)")

    if responses:
        print()
        print("Scores so far:")
        for i, r in enumerate(responses, start=1):
            star_str = ""
            if isinstance(r.get("star"), dict):
                flags = "".join(
                    "1" if r["star"].get(k) else "0"
                    for k in ("situation", "task", "action", "result")
                )
                star_str = f" STAR={flags}"
            print(f"  {i}. [{r.get('competency', '?')}] {r.get('score', '?')}/5{star_str}")

    if answered < total:
        next_q = bank[answered]
        print()
        print(f"Next: {next_q['competency']} — Q{next_q['q_number']}")
    return 0


def cmd_list(args, record: dict) -> int:
    bank = parse_bank(Path(args.bank))
    responses = record.get("responses", [])
    answered = len(responses)

    print(f"Question bank: {len(bank)} questions total, {answered} answered.")
    print()
    for i, q in enumerate(bank, start=1):
        marker = "[X]" if i <= answered else ("[>]" if i == answered + 1 else "[ ]")
        print(f"{marker} {i:2d}. [{q['competency']}] Q{q['q_number']}: {q['question'][:70]}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Drive a behavioral interview session one question at a time.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--start", action="store_true", help="Create a new record.")
    mode.add_argument("--next", action="store_true", help="Show the next unanswered question.")
    mode.add_argument("--respond", action="store_true", help="Record a response and advance.")
    mode.add_argument("--status", action="store_true", help="Show interview progress.")
    mode.add_argument("--list", action="store_true", help="List all questions with status markers.")

    parser.add_argument("--bank", help="Path to question bank markdown file.")
    parser.add_argument("--record", required=True, help="Path to interview record JSON.")

    # --start fields
    parser.add_argument("--candidate", help="Candidate name (for --start).")
    parser.add_argument("--role", help="Target role (for --start).")
    parser.add_argument("--level", help="Seniority level (for --start).")
    parser.add_argument("--interviewer", help="Interviewer name (for --start).")
    parser.add_argument("--date", help="Interview date YYYY-MM-DD (for --start; defaults to today).")

    # --respond fields
    parser.add_argument("--score", type=int, help="Score 1-5 (for --respond).")
    parser.add_argument("--star", help="4-char STAR string like 1111 (for --respond).")
    parser.add_argument("--summary", help="Response summary (for --respond).")
    parser.add_argument("--quote", help="Verbatim candidate quote (for --respond).")
    parser.add_argument("--notes", help="Interviewer notes (for --respond).")

    args = parser.parse_args()

    # Most commands need --bank (except --start pre-check, but --start reads
    # the bank to count questions, so require it there too).
    if not args.bank:
        print("Error: --bank is required for all commands.", file=sys.stderr)
        return 1

    record_path = Path(args.record)
    record = load_record(record_path)

    if args.start:
        if not args.candidate or not args.role or not args.interviewer:
            print(
                "Error: --start requires --candidate, --role, and --interviewer.",
                file=sys.stderr,
            )
            return 1
        return cmd_start(args, record)

    if not record:
        print(
            f"Error: record {args.record} not found or empty. "
            f"Run --start first.",
            file=sys.stderr,
        )
        return 1

    if args.next:
        return cmd_next(args, record)
    if args.respond:
        if args.score is None:
            print("Error: --respond requires --score", file=sys.stderr)
            return 1
        if not (1 <= args.score <= 5):
            print(f"Error: --score must be 1-5, got {args.score}", file=sys.stderr)
            return 1
        return cmd_respond(args, record)
    if args.status:
        return cmd_status(args, record)
    if args.list:
        return cmd_list(args, record)

    return 1


if __name__ == "__main__":
    sys.exit(main())
