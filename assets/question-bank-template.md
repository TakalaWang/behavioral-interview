# Behavioral Interview Question Bank

*Template matching the exact output of `scripts/generate-questions.py`. An agent generating a question bank manually (without the script) should produce this structure so that downstream workflows can consume it. An agent reviewing / editing output from the script can use this as a reference for the fields.*

*To see a fully-populated version for a real scenario, look at `examples/example-question-bank.md` (English) or `examples/example-question-bank-zh.md` (繁體中文).*

## Candidate Information
- **Target Role**: [Job Title as entered]
- **Role Category**: [engineering / product / design / marketing / sales / operations / finance / hr-people / customer-success / research / legal / healthcare / leadership]
- **Seniority Level**: [junior / mid / senior / staff / manager / director / vp]
- **Industry**: [general / tech / fintech / healthcare / ... — free-form context]
- **Generated Date**: [YYYY-MM-DD]

## Selected Competencies
| # | Competency | Category | Priority |
|---|---|---|---|
| 1 | [competency-key] | Universal | Critical |
| 2 | [competency-key] | Universal | Critical |
| 3 | [competency-key] | Universal | Critical |
| 4 | [competency-key] | Universal | Important |
| 5 | [competency-key] | [Role]-specific | Important |
| 6 | [competency-key] | [Role]-specific | Important |
| 7 | [competency-key] | [Role]-specific | Important |

Notes on the table:
- **Competency** is the key from `ROLE_COMPETENCIES` / `UNIVERSAL_COMPETENCIES` (English lowercase with hyphens, e.g. `communication`, `technical-decision-making`). Keep in English even in Chinese output because these are dict keys used by `generate-report.py`.
- **Category** is `Universal` for universal competencies, `[Role]-specific` for role-specific ones. When a leadership competency (team-building, strategic-vision, performance-management, change-management) is injected into a manager+ level role, it is labeled `Leadership-specific` instead of the functional role category.
- **Priority** is `Critical` for the first 3 competencies (usually universal) and `Important` for the rest. Scripts do NOT emit "Nice-to-Have".

---

## Competency: [competency-key]
*[One-line description of what this competency measures]*

### Q1: [Question text — must use past-tense behavioral framing ("Tell me about a time...")]
**Purpose**: Evaluate [competency-key]
**Look For**: [Specific behavioral indicators — what makes a strong answer]

**Follow-Up Probes**:
1. [Probe that targets the weakest STAR element]
2. [Probe that asks for alternatives considered]
3. [Probe that asks for learning or would-do-differently]

**Scoring Anchors**:
- 5: Rich STAR with quantified impact and clear personal ownership
- 3: Complete STAR but lacking specificity or depth
- 1: Hypothetical, team-only language, or no relevant example

### Q2: [Question text]
[Repeat the same fields for the next question within this competency...]

---

## Competency: [next-competency-key]
[Repeat the same pattern for each competency...]

---

## Interview Flow Recommendations
- **Warm-up** (5 min): Start with a universal competency question — communication or collaboration
- **Core competencies** (30-40 min): Cover questions in priority order
- **Deep dive** (10-15 min): Spend extra time on the most critical competency
- **Candidate questions** (5-10 min): Reserve time for candidate's questions

## Notes for Interviewer
- Use follow-up probes liberally — they reveal more than prepared answers
- Take notes on specific examples, not just impressions
- Record verbatim quotes when possible for report accuracy
- Watch for STAR completeness: Situation, Task, Action, Result

## Field sources (for agents)

| Template field | How it's populated |
|---|---|
| Target Role | Verbatim from `--title` or parsed LinkedIn URL |
| Role Category | Detected by `detect_role_category()` (can be overridden implicitly via keyword selection) |
| Seniority Level | Detected by `detect_seniority()` (can be overridden with `--level`) |
| Industry | From `--industry` flag (default: `general`) — display-only hint, does NOT filter questions |
| Generated Date | Today's date at generation time |
| Competencies | Selected by `select_competencies()` based on category + level |
| Question templates | From `QUESTION_TEMPLATES` (English) or `QUESTION_TEMPLATES_ZH_TW` (`--lang zh-TW`); fallback to generic templates if no entry exists for the competency |
