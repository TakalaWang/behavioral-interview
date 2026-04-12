#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
generate-report.py — Generate a candidate analysis report from an interview record.

Usage:
    uv run scripts/generate-report.py --input interview.json --output report.md
    uv run scripts/generate-report.py --input interview.json           # stdout
    uv run scripts/generate-report.py --example                        # print example input format

Input JSON format:
{
  "candidate": "Jane Doe",
  "role": "Senior Software Engineer",
  "level": "senior",
  "interviewer": "John Smith",
  "date": "2026-04-13",
  "responses": [
    {
      "question": "Tell me about a time...",
      "competency": "problem-solving",
      "score": 4,
      "star": {"situation": true, "task": true, "action": true, "result": false},
      "summary": "Candidate described a complex debugging session...",
      "quote": "I spent three hours narrowing it down...",
      "notes": "Strong systematic approach, could quantify impact better"
    }
  ]
}

Exit codes:
    0 - Success
    1 - Invalid input or missing file
    2 - Invalid JSON structure
"""

import argparse
import json
import sys
from pathlib import Path
from collections import defaultdict
from statistics import mean


EXAMPLE_INPUT = {
    "candidate": "Jane Doe",
    "role": "Senior Software Engineer",
    "level": "senior",
    "interviewer": "John Smith",
    "date": "2026-04-13",
    "responses": [
        {
            "question": "Tell me about a complex technical decision you made.",
            "competency": "technical-decision-making",
            "score": 4,
            "star": {"situation": True, "task": True, "action": True, "result": True},
            "summary": "Candidate described evaluating database options for a new service...",
            "quote": "I built a proof of concept for three options before recommending Postgres.",
            "notes": "Strong methodology, clear trade-off analysis"
        },
        {
            "question": "Describe a time you disagreed with a teammate.",
            "competency": "conflict-resolution",
            "score": 3,
            "star": {"situation": True, "task": True, "action": True, "result": False},
            "summary": "Disagreement over API design, resolved through code review discussion",
            "quote": "",
            "notes": "Outcome was vague — didn't describe measurable resolution"
        }
    ]
}


def compute_competency_scores(responses: list[dict]) -> dict:
    """Compute average score and STAR completeness per competency."""
    by_comp = defaultdict(list)
    for r in responses:
        by_comp[r["competency"]].append(r)

    results = {}
    for comp, rs in by_comp.items():
        scores = [r["score"] for r in rs]
        star_keys = ["situation", "task", "action", "result"]
        star_completeness = []
        for r in rs:
            if "star" in r:
                present = sum(1 for k in star_keys if r["star"].get(k))
                star_completeness.append(present / 4.0)

        results[comp] = {
            "count": len(rs),
            "avg_score": mean(scores) if scores else 0,
            "min_score": min(scores) if scores else 0,
            "max_score": max(scores) if scores else 0,
            "star_completeness": mean(star_completeness) if star_completeness else 0,
            "responses": rs,
        }
    return results


def compute_star_stats(responses: list[dict]) -> dict:
    """Compute aggregate STAR statistics."""
    elements = {"situation": 0, "task": 0, "action": 0, "result": 0}
    total = 0
    complete = 0
    for r in responses:
        if "star" in r:
            total += 1
            all_present = True
            for k in elements:
                if r["star"].get(k):
                    elements[k] += 1
                else:
                    all_present = False
            if all_present:
                complete += 1

    rates = {k: (v / total if total else 0) for k, v in elements.items()}
    strongest = max(rates, key=rates.get) if rates else "n/a"
    weakest = min(rates, key=rates.get) if rates else "n/a"

    return {
        "total_responses": total,
        "complete_star_count": complete,
        "complete_star_rate": complete / total if total else 0,
        "element_rates": rates,
        "strongest_element": strongest,
        "weakest_element": weakest,
    }


def compute_recommendation(overall_avg: float, competency_scores: dict) -> tuple[str, str]:
    """Compute hiring recommendation and rationale."""
    # Check for critical competency failure
    critical_failures = [
        comp for comp, data in competency_scores.items()
        if data["avg_score"] < 2.0
    ]

    if critical_failures:
        return (
            "No Hire",
            f"Critical failure in: {', '.join(critical_failures)}. "
            f"One or more competencies scored below the minimum bar (2.0)."
        )

    if overall_avg >= 4.0:
        label = "Strong Hire"
        rationale = "Candidate consistently exceeded expectations across competencies."
    elif overall_avg >= 3.5:
        label = "Hire"
        rationale = "Candidate meets expectations with demonstrable strengths."
    elif overall_avg >= 3.0:
        label = "Lean Hire"
        rationale = "Candidate meets minimum bar; development areas should be monitored."
    elif overall_avg >= 2.5:
        label = "Lean No Hire"
        rationale = "Candidate falls below the bar in multiple areas despite some positives."
    else:
        label = "No Hire"
        rationale = "Candidate does not meet minimum expectations across evaluated competencies."

    return label, rationale


def star_rating(score: float) -> str:
    """Convert numeric score to star visualization."""
    full = int(score)
    half = 1 if (score - full) >= 0.5 else 0
    empty = 5 - full - half
    return "★" * full + "½" * half + "☆" * empty


def generate_report(data: dict) -> str:
    """Generate the markdown report from interview data."""
    responses = data.get("responses", [])
    if not responses:
        raise ValueError("No responses found in input data")

    scores = [r["score"] for r in responses]
    overall_avg = mean(scores)

    comp_scores = compute_competency_scores(responses)
    star_stats = compute_star_stats(responses)
    recommendation, rationale = compute_recommendation(overall_avg, comp_scores)

    out = []
    out.append("# Candidate Interview Analysis Report\n")
    out.append("## Overview")
    out.append("| Field | Value |")
    out.append("|---|---|")
    out.append(f"| **Candidate** | {data.get('candidate', 'N/A')} |")
    out.append(f"| **Target Role** | {data.get('role', 'N/A')} |")
    out.append(f"| **Seniority Level** | {data.get('level', 'N/A')} |")
    out.append(f"| **Interview Date** | {data.get('date', 'N/A')} |")
    out.append(f"| **Interviewer(s)** | {data.get('interviewer', 'N/A')} |")
    out.append(f"| **Overall Score** | {overall_avg:.2f} / 5.00 |")
    out.append(f"| **Recommendation** | **{recommendation}** |")
    out.append("")

    # Executive summary
    out.append("## Executive Summary\n")
    strengths = [c for c, d in comp_scores.items() if d["avg_score"] >= 4.0]
    concerns = [c for c, d in comp_scores.items() if d["avg_score"] < 3.0]

    summary_parts = [
        f"{data.get('candidate', 'The candidate')} interviewed for the "
        f"{data.get('role', 'target role')} position "
        f"({data.get('level', 'unspecified')} level)."
    ]
    if strengths:
        summary_parts.append(
            f"Demonstrated strength in: {', '.join(strengths)}."
        )
    if concerns:
        summary_parts.append(
            f"Areas of concern include: {', '.join(concerns)}."
        )
    summary_parts.append(f"Overall average score: {overall_avg:.2f}/5.00.")
    out.append(" ".join(summary_parts))
    out.append("")

    # Competency breakdown
    out.append("## Competency Breakdown\n")
    sorted_comps = sorted(comp_scores.items(), key=lambda x: -x[1]["avg_score"])
    for comp, data_c in sorted_comps:
        rating = star_rating(data_c["avg_score"])
        out.append(f"### {comp} — {data_c['avg_score']:.2f}/5.00 {rating}")
        out.append(f"**Questions asked**: {data_c['count']}")
        out.append(f"**Range**: {data_c['min_score']} - {data_c['max_score']}")
        out.append(f"**STAR completeness**: {data_c['star_completeness']:.0%}")
        out.append("")
        out.append("**Key Evidence**:")
        for r in data_c["responses"]:
            out.append(f"- **Q**: {r['question']}")
            out.append(f"  **Score**: {r['score']}/5 — {r.get('summary', 'No summary')}")
            if r.get("quote"):
                out.append(f"  > \"{r['quote']}\"")
            if r.get("notes"):
                out.append(f"  *Notes*: {r['notes']}")
        out.append("")

    # STAR analysis
    out.append("## STAR Response Quality Analysis\n")
    out.append("| Metric | Value |")
    out.append("|---|---|")
    out.append(f"| **Total Responses Analyzed** | {star_stats['total_responses']} |")
    out.append(f"| **Complete STAR Rate** | {star_stats['complete_star_rate']:.0%} |")
    out.append(f"| **Strongest Element** | {star_stats['strongest_element']} ({star_stats['element_rates'].get(star_stats['strongest_element'], 0):.0%}) |")
    out.append(f"| **Weakest Element** | {star_stats['weakest_element']} ({star_stats['element_rates'].get(star_stats['weakest_element'], 0):.0%}) |")
    out.append("")
    out.append("**Element-by-element breakdown**:")
    for elem in ["situation", "task", "action", "result"]:
        rate = star_stats["element_rates"].get(elem, 0)
        out.append(f"- **{elem.capitalize()}**: {rate:.0%}")
    out.append("")

    # Strengths & development
    if strengths:
        out.append("## Strengths\n")
        for s in strengths:
            data_s = comp_scores[s]
            out.append(f"**{s}** ({data_s['avg_score']:.1f}/5.0)")
            top_response = max(data_s["responses"], key=lambda r: r["score"])
            out.append(f"- Evidence: {top_response.get('summary', 'N/A')}")
            out.append("")

    if concerns:
        out.append("## Development Areas\n")
        for c in concerns:
            data_c = comp_scores[c]
            out.append(f"**{c}** ({data_c['avg_score']:.1f}/5.0)")
            weakest_response = min(data_c["responses"], key=lambda r: r["score"])
            out.append(f"- Concern: {weakest_response.get('notes', weakest_response.get('summary', 'N/A'))}")
            out.append("")

    # Recommendation
    out.append("## Hiring Recommendation\n")
    out.append(f"**Recommendation: {recommendation}**\n")
    out.append(f"**Rationale**: {rationale}")
    out.append("")

    out.append("**Suggested Next Steps**:")
    if recommendation in ("Strong Hire", "Hire"):
        out.append("- [ ] Proceed to next interview round")
        out.append("- [ ] Conduct reference checks")
        if concerns:
            out.append(f"- [ ] Validate concerns in: {', '.join(concerns)}")
    elif recommendation == "Lean Hire":
        out.append("- [ ] Additional interview to explore development areas")
        out.append("- [ ] Team debrief on fit")
    else:
        out.append("- [ ] Share specific feedback with recruiting")
        out.append("- [ ] Consider for other roles if applicable")
    out.append("")
    out.append("---\n")
    out.append(f"*Report generated from behavioral interview data. "
               f"Combine with other assessment methods (technical, reference, etc.) "
               f"for final hiring decision.*")

    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(
        description="Generate a candidate analysis report from interview records",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Generate a markdown report from an interview record
  %(prog)s --input jane-interview.json --output jane-report.md

  # Print to stdout instead of a file
  %(prog)s --input jane-interview.json

  # Get just the statistics as JSON (e.g. to pipe into dashboards)
  %(prog)s --input jane-interview.json --json

  # See what the input JSON should look like
  %(prog)s --example

The report includes: overall score, hiring recommendation (Strong Hire..No Hire),
per-competency breakdown sorted by score, STAR completeness analysis, strengths,
development areas, and suggested next steps.

Recommendation thresholds (overall avg):
  ≥ 4.0  Strong Hire
  3.5-3.9 Hire
  3.0-3.4 Lean Hire
  2.5-2.9 Lean No Hire
  < 2.5  No Hire
Critical competency < 2.0 overrides to No Hire regardless of overall.
""",
    )
    parser.add_argument("--input", "-i", help="Input JSON file path")
    parser.add_argument("--output", "-o", help="Output markdown file (default: stdout)")
    parser.add_argument("--example", action="store_true", help="Print example input JSON format")
    parser.add_argument("--json", action="store_true", help="Output statistics as JSON")

    args = parser.parse_args()

    if args.example:
        print(json.dumps(EXAMPLE_INPUT, indent=2, ensure_ascii=False))
        return 0

    if not args.input:
        print("Error: --input is required. Use --example to see the expected JSON format.", file=sys.stderr)
        return 1

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        return 1

    try:
        data = json.loads(input_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {args.input}: {e}", file=sys.stderr)
        return 2

    if "responses" not in data or not isinstance(data["responses"], list):
        print("Error: Input JSON must contain a 'responses' array. Run --example to see the format.", file=sys.stderr)
        return 2

    if args.json:
        responses = data["responses"]
        overall = mean(r["score"] for r in responses)
        comp_scores = compute_competency_scores(responses)
        star_stats = compute_star_stats(responses)
        recommendation, rationale = compute_recommendation(overall, comp_scores)
        output = json.dumps({
            "overall_score": round(overall, 2),
            "recommendation": recommendation,
            "rationale": rationale,
            "competency_scores": {
                c: {
                    "avg": round(d["avg_score"], 2),
                    "star_completeness": round(d["star_completeness"], 2),
                    "count": d["count"],
                }
                for c, d in comp_scores.items()
            },
            "star_stats": {
                k: v for k, v in star_stats.items()
                if k != "responses"
            },
        }, indent=2, ensure_ascii=False)
    else:
        try:
            output = generate_report(data)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 2

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Report written to {args.output}", file=sys.stderr)
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
