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
    """Compute hiring recommendation label + rationale.

    Always returns English internal keys. Callers that want localized
    display text should pass the label through RECOMMENDATION_LOCALIZED.
    """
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


# Markdown rendering labels for report sections, keyed by language.
REPORT_LABELS = {
    "en": {
        "report_title": "Candidate Interview Analysis Report",
        "overview": "Overview",
        "field": "Field",
        "value": "Value",
        "candidate": "Candidate",
        "target_role": "Target Role",
        "seniority_level": "Seniority Level",
        "interview_date": "Interview Date",
        "interviewers": "Interviewer(s)",
        "overall_score": "Overall Score",
        "recommendation": "Recommendation",
        "executive_summary": "Executive Summary",
        "exec_interviewed_for": "{candidate} interviewed for the {role} position ({level} level).",
        "exec_strengths": "Demonstrated strength in: {list}.",
        "exec_concerns": "Areas of concern include: {list}.",
        "exec_avg": "Overall average score: {avg}/5.00.",
        "competency_breakdown": "Competency Breakdown",
        "questions_asked": "Questions asked",
        "range": "Range",
        "star_completeness": "STAR completeness",
        "key_evidence": "Key Evidence",
        "q": "Q",
        "score": "Score",
        "no_summary": "No summary",
        "notes": "Notes",
        "star_analysis": "STAR Response Quality Analysis",
        "metric": "Metric",
        "total_responses": "Total Responses Analyzed",
        "complete_star_rate": "Complete STAR Rate",
        "strongest_element": "Strongest Element",
        "weakest_element": "Weakest Element",
        "element_breakdown": "Element-by-element breakdown",
        "strengths": "Strengths",
        "evidence": "Evidence",
        "development_areas": "Development Areas",
        "concern": "Concern",
        "hiring_recommendation": "Hiring Recommendation",
        "recommendation_prefix": "Recommendation",
        "rationale": "Rationale",
        "suggested_next_steps": "Suggested Next Steps",
        "next_proceed": "Proceed to next interview round",
        "next_reference": "Conduct reference checks",
        "next_validate": "Validate concerns in: {list}",
        "next_additional_interview": "Additional interview to explore development areas",
        "next_team_debrief": "Team debrief on fit",
        "next_share_feedback": "Share specific feedback with recruiting",
        "next_other_roles": "Consider for other roles if applicable",
        "footer": "*Report generated from behavioral interview data. Combine with other assessment methods (technical, reference, etc.) for final hiring decision.*",
        "situation": "Situation",
        "task": "Task",
        "action": "Action",
        "result": "Result",
        "panel_disagreements": "Panel Disagreements",
        "panel_disagreements_intro": "The following competencies had a score spread of 2+ across panel members. Calibrate before finalizing.",
        "panel_no_disagreements": "No significant score disagreements across the panel (all spreads < 2).",
        "score_range": "range",
    },
    "zh-TW": {
        "report_title": "候選人面試分析報告",
        "overview": "總覽",
        "field": "欄位",
        "value": "內容",
        "candidate": "候選人",
        "target_role": "目標職位",
        "seniority_level": "資深程度",
        "interview_date": "面試日期",
        "interviewers": "面試官",
        "overall_score": "總分",
        "recommendation": "建議",
        "executive_summary": "評估摘要",
        "exec_interviewed_for": "{candidate} 參與 {role}({level} 層級)的面試。",
        "exec_strengths": "表現突出的職能:{list}。",
        "exec_concerns": "需關注的職能:{list}。",
        "exec_avg": "總平均分數:{avg}/5.00。",
        "competency_breakdown": "職能分項評估",
        "questions_asked": "題目數",
        "range": "分數範圍",
        "star_completeness": "STAR 完整度",
        "key_evidence": "關鍵佐證",
        "q": "題",
        "score": "分數",
        "no_summary": "無摘要",
        "notes": "備註",
        "star_analysis": "STAR 回答品質分析",
        "metric": "指標",
        "total_responses": "已分析回答數",
        "complete_star_rate": "STAR 完整率",
        "strongest_element": "最強元素",
        "weakest_element": "最弱元素",
        "element_breakdown": "各元素出現率",
        "strengths": "優勢",
        "evidence": "佐證",
        "development_areas": "發展空間",
        "concern": "疑慮",
        "hiring_recommendation": "錄用建議",
        "recommendation_prefix": "建議",
        "rationale": "理由",
        "suggested_next_steps": "建議後續步驟",
        "next_proceed": "進入下一輪面試",
        "next_reference": "進行資歷查核 (reference check)",
        "next_validate": "在後續流程中進一步驗證:{list}",
        "next_additional_interview": "加開一輪面試深入探討發展空間",
        "next_team_debrief": "團隊 debrief 討論適配度",
        "next_share_feedback": "將具體回饋交給招募團隊",
        "next_other_roles": "評估是否適合其他職位",
        "footer": "*本報告由行為面試資料產生。最終錄用決策請結合技術面試、資歷查核等其他評估方式。*",
        "situation": "情境 (Situation)",
        "task": "任務 (Task)",
        "action": "行動 (Action)",
        "result": "結果 (Result)",
        "panel_disagreements": "面試官之間的評分分歧",
        "panel_disagreements_intro": "下列職能在面試官之間出現 2 分以上的差距,定案前請先 calibrate。",
        "panel_no_disagreements": "面試官之間沒有顯著分歧(所有差距 < 2)。",
        "score_range": "差距",
    },
}

# Recommendation display strings (keyed by lang, then by internal English key)
RECOMMENDATION_LOCALIZED = {
    "en": {
        "Strong Hire": "Strong Hire",
        "Hire": "Hire",
        "Lean Hire": "Lean Hire",
        "Lean No Hire": "Lean No Hire",
        "No Hire": "No Hire",
    },
    "zh-TW": {
        "Strong Hire": "強力錄用 (Strong Hire)",
        "Hire": "錄用 (Hire)",
        "Lean Hire": "傾向錄用 (Lean Hire)",
        "Lean No Hire": "傾向不錄用 (Lean No Hire)",
        "No Hire": "不錄用 (No Hire)",
    },
}

# Rationale translations (keyed on the English prefix to avoid re-running logic)
RATIONALE_LOCALIZED_ZH = {
    "Candidate consistently exceeded expectations across competencies.":
        "候選人在各項職能上一貫地超越預期。",
    "Candidate meets expectations with demonstrable strengths.":
        "候選人符合預期,並展現具體優勢。",
    "Candidate meets minimum bar; development areas should be monitored.":
        "候選人達到基本門檻,但有需持續追蹤的發展空間。",
    "Candidate falls below the bar in multiple areas despite some positives.":
        "候選人在多個面向低於門檻,雖有部分正面表現。",
    "Candidate does not meet minimum expectations across evaluated competencies.":
        "候選人在所評估的職能上未達最低預期。",
}


def localize_rationale(rationale: str, lang: str) -> str:
    """Translate a rationale string. Handles both standard templates and the
    dynamic 'Critical failure in: ...' prefix for the override path."""
    if lang != "zh-TW":
        return rationale
    if rationale in RATIONALE_LOCALIZED_ZH:
        return RATIONALE_LOCALIZED_ZH[rationale]
    if rationale.startswith("Critical failure in:"):
        # "Critical failure in: X, Y. One or more competencies scored below the minimum bar (2.0)."
        import re as _re
        m = _re.match(r"Critical failure in: (.+?)\. One or more.*", rationale)
        failures = m.group(1) if m else "—"
        return (
            f"關鍵職能不合格:{failures}。"
            f"有一項以上的職能分數低於最低門檻 (2.0)。"
        )
    return rationale


def star_rating(score: float) -> str:
    """Convert numeric score to star visualization."""
    full = int(score)
    half = 1 if (score - full) >= 0.5 else 0
    empty = 5 - full - half
    return "★" * full + "½" * half + "☆" * empty


def _check_input_types(data: dict) -> None:
    """Defensive type check for the subset of fields that would cause crashes
    or garbled output downstream. Raises ValueError with a clear message if
    the data has the wrong shape.

    This is a lightweight version of record-interview.py's validate() focused
    on the minimum needed to keep generate_report() from crashing or
    producing nonsense. Matches the same rules:
      - candidate/role/level/interviewer must be strings if present
      - each response's score must be int/float (not bool, not string)
      - each response's question/competency must be strings
    """
    for field in ("candidate", "role", "level", "interviewer"):
        if field in data and not isinstance(data[field], str):
            raise ValueError(
                f"'{field}' must be a string, got {type(data[field]).__name__}: "
                f"{data[field]!r}. Run scripts/record-interview.py --validate "
                f"to see all validation issues."
            )

    for i, r in enumerate(data.get("responses", []) or []):
        if not isinstance(r, dict):
            raise ValueError(f"Response {i}: must be an object, got {type(r).__name__}")
        score = r.get("score")
        # bool is a subclass of int in Python; reject it explicitly.
        if not isinstance(score, (int, float)) or isinstance(score, bool):
            raise ValueError(
                f"Response {i}: 'score' must be a number 1-5, got "
                f"{type(score).__name__}: {score!r}"
            )
        for field in ("question", "competency"):
            if field in r and not isinstance(r[field], str):
                raise ValueError(
                    f"Response {i}: '{field}' must be a string, got "
                    f"{type(r[field]).__name__}: {r[field]!r}"
                )


def generate_report(data: dict, lang: str = "en") -> str:
    """Generate the markdown report from interview data in the requested language."""
    responses = data.get("responses", [])
    if not responses:
        raise ValueError("No responses found in input data")

    _check_input_types(data)

    scores = [r["score"] for r in responses]
    overall_avg = mean(scores)

    comp_scores = compute_competency_scores(responses)
    star_stats = compute_star_stats(responses)
    recommendation, rationale = compute_recommendation(overall_avg, comp_scores)

    L = REPORT_LABELS.get(lang, REPORT_LABELS["en"])
    rec_display = RECOMMENDATION_LOCALIZED.get(lang, RECOMMENDATION_LOCALIZED["en"]).get(
        recommendation, recommendation
    )
    rationale_display = localize_rationale(rationale, lang)

    out = []
    out.append(f"# {L['report_title']}\n")
    out.append(f"## {L['overview']}")
    out.append(f"| {L['field']} | {L['value']} |")
    out.append("|---|---|")
    out.append(f"| **{L['candidate']}** | {data.get('candidate', 'N/A')} |")
    out.append(f"| **{L['target_role']}** | {data.get('role', 'N/A')} |")
    out.append(f"| **{L['seniority_level']}** | {data.get('level', 'N/A')} |")
    out.append(f"| **{L['interview_date']}** | {data.get('date', 'N/A')} |")
    out.append(f"| **{L['interviewers']}** | {data.get('interviewer', 'N/A')} |")
    out.append(f"| **{L['overall_score']}** | {overall_avg:.2f} / 5.00 |")
    out.append(f"| **{L['recommendation']}** | **{rec_display}** |")
    out.append("")

    # Executive summary
    out.append(f"## {L['executive_summary']}\n")
    strengths = [c for c, d in comp_scores.items() if d["avg_score"] >= 4.0]
    concerns = [c for c, d in comp_scores.items() if d["avg_score"] < 3.0]

    summary_parts = [
        L["exec_interviewed_for"].format(
            candidate=data.get("candidate", "The candidate"),
            role=data.get("role", "target role"),
            level=data.get("level", "unspecified"),
        )
    ]
    if strengths:
        summary_parts.append(L["exec_strengths"].format(list=", ".join(strengths)))
    if concerns:
        summary_parts.append(L["exec_concerns"].format(list=", ".join(concerns)))
    summary_parts.append(L["exec_avg"].format(avg=f"{overall_avg:.2f}"))
    out.append(" ".join(summary_parts))
    out.append("")

    # Competency breakdown
    out.append(f"## {L['competency_breakdown']}\n")
    sorted_comps = sorted(comp_scores.items(), key=lambda x: -x[1]["avg_score"])
    for comp, data_c in sorted_comps:
        rating = star_rating(data_c["avg_score"])
        out.append(f"### {comp} — {data_c['avg_score']:.2f}/5.00 {rating}")
        out.append(f"**{L['questions_asked']}**: {data_c['count']}")
        out.append(f"**{L['range']}**: {data_c['min_score']} - {data_c['max_score']}")
        out.append(f"**{L['star_completeness']}**: {data_c['star_completeness']:.0%}")
        out.append("")
        out.append(f"**{L['key_evidence']}**:")
        for r in data_c["responses"]:
            out.append(f"- **{L['q']}**: {r['question']}")
            out.append(f"  **{L['score']}**: {r['score']}/5 — {r.get('summary', L['no_summary'])}")
            if r.get("quote"):
                out.append(f"  > \"{r['quote']}\"")
            if r.get("notes"):
                out.append(f"  *{L['notes']}*: {r['notes']}")
        out.append("")

    # Panel disagreements (only rendered for merged panel records)
    if "disagreements" in data or "panel" in data:
        out.append(f"## {L['panel_disagreements']}\n")
        disagreements = data.get("disagreements", []) or []
        if disagreements:
            out.append(L["panel_disagreements_intro"])
            out.append("")
            for d in disagreements:
                scores_str = ", ".join(
                    f"{s['by']} = {s['avg_score']}"
                    for s in d.get("interviewer_scores", [])
                )
                out.append(
                    f"- **{d['competency']}** — {L['score_range']}: {d['range']} "
                    f"({scores_str})"
                )
        else:
            out.append(L["panel_no_disagreements"])
        out.append("")

    # STAR analysis
    out.append(f"## {L['star_analysis']}\n")
    out.append(f"| {L['metric']} | {L['value']} |")
    out.append("|---|---|")
    out.append(f"| **{L['total_responses']}** | {star_stats['total_responses']} |")
    out.append(f"| **{L['complete_star_rate']}** | {star_stats['complete_star_rate']:.0%} |")
    out.append(f"| **{L['strongest_element']}** | {star_stats['strongest_element']} ({star_stats['element_rates'].get(star_stats['strongest_element'], 0):.0%}) |")
    out.append(f"| **{L['weakest_element']}** | {star_stats['weakest_element']} ({star_stats['element_rates'].get(star_stats['weakest_element'], 0):.0%}) |")
    out.append("")
    out.append(f"**{L['element_breakdown']}**:")
    for elem in ["situation", "task", "action", "result"]:
        rate = star_stats["element_rates"].get(elem, 0)
        out.append(f"- **{L[elem]}**: {rate:.0%}")
    out.append("")

    # Strengths & development
    if strengths:
        out.append(f"## {L['strengths']}\n")
        for s in strengths:
            data_s = comp_scores[s]
            out.append(f"**{s}** ({data_s['avg_score']:.1f}/5.0)")
            top_response = max(data_s["responses"], key=lambda r: r["score"])
            out.append(f"- {L['evidence']}: {top_response.get('summary', 'N/A')}")
            out.append("")

    if concerns:
        out.append(f"## {L['development_areas']}\n")
        for c in concerns:
            data_c = comp_scores[c]
            out.append(f"**{c}** ({data_c['avg_score']:.1f}/5.0)")
            weakest_response = min(data_c["responses"], key=lambda r: r["score"])
            out.append(f"- {L['concern']}: {weakest_response.get('notes', weakest_response.get('summary', 'N/A'))}")
            out.append("")

    # Recommendation
    out.append(f"## {L['hiring_recommendation']}\n")
    out.append(f"**{L['recommendation_prefix']}: {rec_display}**\n")
    out.append(f"**{L['rationale']}**: {rationale_display}")
    out.append("")

    out.append(f"**{L['suggested_next_steps']}**:")
    if recommendation in ("Strong Hire", "Hire"):
        out.append(f"- [ ] {L['next_proceed']}")
        out.append(f"- [ ] {L['next_reference']}")
        if concerns:
            out.append(f"- [ ] {L['next_validate'].format(list=', '.join(concerns))}")
    elif recommendation == "Lean Hire":
        out.append(f"- [ ] {L['next_additional_interview']}")
        out.append(f"- [ ] {L['next_team_debrief']}")
    else:
        out.append(f"- [ ] {L['next_share_feedback']}")
        out.append(f"- [ ] {L['next_other_roles']}")
    out.append("")
    out.append("---\n")
    out.append(L["footer"])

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
    parser.add_argument("--lang", choices=["en", "zh-TW"], default="en",
                        help="Report language (default: en). zh-TW emits Traditional "
                             "Chinese section headers, labels, recommendation text, and "
                             "rationales. Candidate content (summary, quote, notes) is "
                             "passed through verbatim.")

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
        try:
            _check_input_types(data)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 2
        responses = data["responses"]
        overall = mean(r["score"] for r in responses)
        comp_scores = compute_competency_scores(responses)
        star_stats = compute_star_stats(responses)
        recommendation, rationale = compute_recommendation(overall, comp_scores)
        # recommendation / rationale stay in English as stable internal
        # keys that consumers can match against. The *_display fields
        # give consumers a pre-localized form so they don't have to
        # reimplement the RECOMMENDATION_LOCALIZED / localize_rationale
        # mappings themselves.
        rec_display = RECOMMENDATION_LOCALIZED.get(
            args.lang, RECOMMENDATION_LOCALIZED["en"]
        ).get(recommendation, recommendation)
        rationale_display = localize_rationale(rationale, args.lang)
        output = json.dumps({
            "lang": args.lang,
            "overall_score": round(overall, 2),
            "recommendation": recommendation,
            "recommendation_display": rec_display,
            "rationale": rationale,
            "rationale_display": rationale_display,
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
            output = generate_report(data, lang=args.lang)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 2

    if args.output:
        try:
            Path(args.output).write_text(output, encoding="utf-8")
        except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
            print(f"Error writing --output {args.output}: {e}", file=sys.stderr)
            return 1
        print(f"Report written to {args.output}", file=sys.stderr)
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
