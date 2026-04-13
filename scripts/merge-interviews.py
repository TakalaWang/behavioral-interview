#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
merge-interviews.py — Merge multiple interview records from a panel
of interviewers into a single record that generate-report.py can consume.

Usage:
    uv run scripts/merge-interviews.py alex.json ming.json --output panel.json
    uv run scripts/merge-interviews.py *.json --output panel.json --json

Behavior:
- Inputs must agree on candidate, role, and (if present) level. A mismatch
  is a hard error — merging records for different candidates or roles
  produces garbage downstream.
- Responses from all records are concatenated. Each response is stamped
  with a new "by" field naming its original interviewer so reports can
  show attribution.
- Disagreements are flagged: for any competency where two interviewers
  scored it and the range is >= 2, an entry appears under "disagreements"
  in the merged record. A range of 2+ (e.g. 3 and 5) is the threshold
  used by scoring-rubric.md's calibration guidance.
- Interviewer field becomes "Panel: A, B, C" and a "panel" list is added.
- Date becomes the latest date across inputs.

The merged record passes record-interview.py --validate as-is because
the new fields (by, panel, disagreements) are additive and validate()
ignores unknown keys.

Exit codes:
    0 - Success
    1 - Invalid arguments or input files
    2 - Records conflict on candidate/role/level
"""

import argparse
import json
import sys
from pathlib import Path


def load_record(path: Path) -> dict:
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: file not found: {path}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: {path} is not valid JSON: {e}", file=sys.stderr)
        sys.exit(1)
    if not isinstance(data, dict):
        print(f"Error: {path} must contain a JSON object", file=sys.stderr)
        sys.exit(1)
    return data


def check_consistency(records: list[tuple[Path, dict]]) -> None:
    """All records must agree on candidate, role, and (if any has one) level.

    Different interviewers for the SAME candidate must be merged; anything
    else is a user error. Exits with code 2 on mismatch.
    """
    first_path, first = records[0]
    ref = {
        "candidate": first.get("candidate"),
        "role": first.get("role"),
        "level": first.get("level"),
    }
    for path, rec in records[1:]:
        for key in ("candidate", "role"):
            if rec.get(key) != ref[key]:
                print(
                    f"Error: records disagree on '{key}': "
                    f"{first_path} says {ref[key]!r}, {path} says {rec.get(key)!r}",
                    file=sys.stderr,
                )
                sys.exit(2)
        # Level is optional but if both specify it, they must match.
        if ref["level"] and rec.get("level") and rec.get("level") != ref["level"]:
            print(
                f"Error: records disagree on 'level': "
                f"{first_path} says {ref['level']!r}, {path} says {rec.get('level')!r}",
                file=sys.stderr,
            )
            sys.exit(2)


def find_disagreements(merged_responses: list[dict]) -> list[dict]:
    """Group responses by competency; flag score spread >= 2 across interviewers.

    Only flags when at least two distinct interviewers have scored the same
    competency. Within a single interviewer, spread is expected (different
    questions probe different things).
    """
    by_comp: dict[str, list[dict]] = {}
    for r in merged_responses:
        comp = r.get("competency")
        if not comp:
            continue
        by_comp.setdefault(comp, []).append(r)

    disagreements = []
    for comp, entries in sorted(by_comp.items()):
        # Use the highest single score from each interviewer (not raw
        # individual responses) so one interviewer asking two hard follow-ups
        # doesn't register as disagreement with themselves.
        per_interviewer: dict[str, list[float]] = {}
        for e in entries:
            who = e.get("by") or "unknown"
            score = e.get("score")
            if isinstance(score, (int, float)) and not isinstance(score, bool):
                per_interviewer.setdefault(who, []).append(float(score))

        if len(per_interviewer) < 2:
            continue

        interviewer_avgs = {
            who: sum(scores) / len(scores)
            for who, scores in per_interviewer.items()
        }
        score_range = max(interviewer_avgs.values()) - min(interviewer_avgs.values())
        if score_range >= 2:
            disagreements.append({
                "competency": comp,
                "range": round(score_range, 2),
                "interviewer_scores": [
                    {"by": who, "avg_score": round(avg, 2)}
                    for who, avg in sorted(interviewer_avgs.items())
                ],
            })
    return disagreements


def merge_records(records: list[tuple[Path, dict]]) -> dict:
    check_consistency(records)

    # Core metadata from the first record that defines each field.
    first = records[0][1]
    merged: dict = {
        "candidate": first.get("candidate", ""),
        "role": first.get("role", ""),
    }
    for _, rec in records:
        if "level" in rec:
            merged["level"] = rec["level"]
            break

    # Latest date wins so downstream reports reflect when the panel finished.
    dates = [rec.get("date") for _, rec in records if rec.get("date")]
    if dates:
        merged["date"] = max(dates)

    # Panel list preserves interview order; interviewer field is a human-
    # readable label generate-report.py will show.
    panel = []
    for _, rec in records:
        who = rec.get("interviewer")
        if who and who not in panel:
            panel.append(who)
    merged["panel"] = panel
    merged["interviewer"] = "Panel: " + ", ".join(panel) if panel else "Panel"

    # Concatenate responses with attribution.
    all_responses = []
    for _, rec in records:
        who = rec.get("interviewer", "unknown")
        for r in rec.get("responses", []):
            stamped = dict(r)
            stamped.setdefault("by", who)
            all_responses.append(stamped)
    merged["responses"] = all_responses

    # Flag disagreements so the report can surface them for calibration.
    merged["disagreements"] = find_disagreements(all_responses)

    return merged


def summarize(merged: dict) -> str:
    lines = []
    lines.append(f"Candidate:    {merged.get('candidate')}")
    lines.append(f"Role:         {merged.get('role')}")
    if "level" in merged:
        lines.append(f"Level:        {merged['level']}")
    lines.append(f"Date:         {merged.get('date', 'n/a')}")
    lines.append(f"Panel:        {', '.join(merged.get('panel', []))}")
    lines.append(f"Responses:    {len(merged.get('responses', []))}")

    disagreements = merged.get("disagreements", [])
    if disagreements:
        lines.append("")
        lines.append(f"Disagreements (score range >= 2): {len(disagreements)}")
        for d in disagreements:
            scores_str = ", ".join(
                f"{s['by']}={s['avg_score']}" for s in d["interviewer_scores"]
            )
            lines.append(f"  - {d['competency']}: range {d['range']} ({scores_str})")
    else:
        lines.append("")
        lines.append("No significant disagreements (all score ranges < 2).")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Merge panel interview records into a single record."
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="Two or more interview record JSON files to merge.",
    )
    parser.add_argument(
        "--output", "-o",
        help="Write merged record to this path (default: stdout).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit the merged record as JSON (default when --output is used).",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print a human-readable summary to stdout (default when no --output).",
    )

    args = parser.parse_args()

    if len(args.inputs) < 2:
        print("Error: --inputs must list at least 2 files", file=sys.stderr)
        return 1

    records = [(Path(p), load_record(Path(p))) for p in args.inputs]
    merged = merge_records(records)

    # Default modes: if --output, write JSON; otherwise print summary.
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8") as f:
            json.dump(merged, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"Merged record written to {out_path}", file=sys.stderr)
        if args.summary:
            print(summarize(merged))
    elif args.json:
        json.dump(merged, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        print(summarize(merged))

    return 0


if __name__ == "__main__":
    sys.exit(main())
