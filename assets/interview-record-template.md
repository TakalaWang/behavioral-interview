# Interview Record

*Template for manual / human-written interview notes. The fields here map 1:1 to the JSON schema used by `scripts/record-interview.py` and `scripts/generate-report.py`. After the interview, an agent can parse this file and call `record-interview.py --add-response` for each question block to build the authoritative JSON record.*

*Alternatively, if you've already built the JSON record directly, run `scripts/record-interview.py --export-markdown record.json --output notes.md` to get this same structure auto-populated.*

## Session Information
- **Candidate Name**: [Name]
- **Target Role**: [Job Title]
- **Seniority Level**: [junior / mid / senior / staff / manager / director / vp]
- **Interviewer**: [Interviewer Name]
- **Date**: [YYYY-MM-DD]

---

## Question Records

### Q1: [Question Text]
**Competency**: [competency-key]
**Score**: [1-5] / 5

**Candidate Response Summary**:
> [2-3 sentences capturing the response. This becomes the `summary` field.]

**STAR Assessment**:
| Element | Present |
|---|---|
| Situation | ✓ / ✗ |
| Task | ✓ / ✗ |
| Action | ✓ / ✗ |
| Result | ✓ / ✗ |

**Notable Quote**:
> "[Verbatim sentence from the candidate. This becomes the `quote` field and is the highest-value content for the final report.]"

**Interviewer Notes**: [Observations that explain the score — not the response itself, but why the response scores where it does. Reference scoring-rubric.md anchors if helpful. This becomes the `notes` field.]

---

### Q2: [Question Text]
[Repeat the same structure for each question...]

---

## Field-to-JSON mapping

| Markdown field | JSON field | Required? |
|---|---|---|
| Candidate Name | `candidate` | Yes |
| Target Role | `role` | Yes |
| Seniority Level | `level` | Optional |
| Interviewer | `interviewer` | Yes |
| Date | `date` | Yes |
| Q text | `responses[].question` | Yes |
| Competency | `responses[].competency` | Yes |
| Score | `responses[].score` | Yes |
| STAR table (✓/✗) | `responses[].star.{situation,task,action,result}` | Optional (bool) |
| Candidate Response Summary | `responses[].summary` | Optional |
| Notable Quote | `responses[].quote` | Optional |
| Interviewer Notes | `responses[].notes` | Optional |

## Tips for writing good records

1. **Quote is the highest-value field**. Write down one verbatim sentence per answer. Without quotes, the final report becomes abstract and unconvincing.
2. **Notes explain the *score*, not the response**. If the summary says "candidate described their migration project", the notes should say "Score 4 because of clear personal ownership and quantified result, but no mention of trade-offs considered."
3. **STAR is all-or-nothing per element**. Use ✗ if the element was missing or too vague to count, ✓ if it was clearly present. Don't use "partial".
4. **Competency must match an English key**. Even in Chinese interviews, `competency` stays in English (e.g. `communication`, `technical-decision-making`) because it's used as a dict key in reports.
5. **Score 5 should be rare**. If every question scores 5, either the bar is too low or the scoring is inflated. See `references/scoring-rubric.md` for calibration anchors.
