---
name: behavioral-interview
description: >
  Generate behavioral interview question banks, conduct structured
  interviews, and produce candidate analysis reports — for interviewers
  and hiring managers running pre-hire assessments. Use when preparing
  behavioral or competency-based questions to ask a candidate for a
  specific job title, role, or LinkedIn job/profile URL; when conducting
  a STAR-method interview session with a candidate; when evaluating a
  candidate's interview responses; or when generating a post-interview
  hiring-decision report. Relevant when the user mentions hiring,
  pre-hire candidate evaluation, behavioral or competency interviews,
  STAR method, or shares a LinkedIn URL and wants interview prep. Do
  NOT trigger for candidate-side interview prep (applying for a job,
  writing a resume or cover letter, practicing self-introductions) or
  for performance reviews of existing employees. Supports English and
  Traditional Chinese (台灣 HR) titles, questions, and reports.
license: MIT
metadata:
  author: takala
  version: "1.0"
compatibility: Requires Python 3.10+ and uv for running scripts.
---

# Behavioral Interview Skill

Generate role-specific behavioral interview question banks, guide structured interview sessions, and produce candidate analysis reports.

## When to Use

- Preparing behavioral interview questions for a specific role or job title
- Conducting a structured behavioral interview with STAR-method evaluation
- Evaluating and scoring a candidate's interview responses
- Generating a post-interview analysis report with hiring recommendations

## Core Workflows

### Workflow 1: Generate Question Bank

**Trigger**: User provides a job title, a LinkedIn URL, or pasted profile text and wants interview questions.

#### Input forms

| Input | How to handle |
|---|---|
| Plain job title ("Senior Software Engineer") | Use directly — pass to `--title` |
| LinkedIn **jobs** URL (`linkedin.com/jobs/view/...`) | Pass to `--linkedin-url`; the script parses the slug to extract title and company without needing to fetch the page |
| LinkedIn **profile** URL (`linkedin.com/in/...`) | URL slug does not contain the title. Use your `WebFetch` tool (or browser automation) to load the page, read the current role from the profile's Experience section, then pass it as `--title`. |
| LinkedIn **company** URL (`linkedin.com/company/...`) | Use `WebFetch` to load the page if you need company context, or simply ask which role at the company the candidate is interviewing for, then pass `--title` |
| **Pasted LinkedIn profile text** (headline, experience entry, or paragraph copied from the profile page) | Parse yourself — read the text, extract the most recent job title, then pass it as `--title`. See "LinkedIn profile text parsing" below for the common patterns. |

#### LinkedIn profile text parsing

When the user pastes text rather than a URL (a very common workflow — they're looking at a profile page and copy the relevant section), you are responsible for parsing it. Common patterns to expect:

| Pattern | Example | How to extract |
|---|---|---|
| Headline with "at" | `Senior Software Engineer at Google` | Title = everything before "at", Company = everything after |
| Headline with pipe | `Senior Backend Engineer \| Stripe \| Remote` | First segment is the title; second is usually company |
| Headline with dash | `Principal PM - Shopify` or `Principal PM – Shopify` | Split on `-`/`–`; title first, company second |
| Headline with comma | `Staff Designer, Figma` | Same as dash |
| Multi-line (Experience entry) | `Senior Data Scientist`<br>`Netflix`<br>`Aug 2023 – Present` | Line 1 = title, line 2 = company, line 3 = tenure |
| Chinese mixed | `資深後端工程師 at 台積電` or `產品經理 ｜ Gogoro` | Same patterns; titles like 「資深後端工程師」 work directly with `--title` because the script supports Chinese titles natively |
| Just a headline, no company | `Senior Software Engineer` | Use as `--title` as-is; ask the user for company context if it would change the question bank (startup vs FAANG is very different) |
| Full summary paragraph | `"I'm a Senior Engineer passionate about scalable systems..."` | Extract the title keyword ("Senior Engineer"), ignore marketing language, pass as `--title` |

**Guardrails**:
- Do not invent a title the candidate didn't actually write. If the text is ambiguous, ask them directly.
- Ignore degree/certification text like "MBA, PMP, CSM" — these aren't job titles.
- Past roles in the Experience section are less relevant than the current role unless the user explicitly asks about a past role.
- If the profile is in a language you can't parse reliably, fall back to `--title` with a best-effort guess and note the uncertainty to the user.

#### Steps

1. Extract the job title, seniority level, and industry from user input (see input forms above)
2. Read [references/competency-matrix.md](references/competency-matrix.md) to identify the top 5-7 competencies for the role
3. For each competency, generate 2-3 behavioral questions in STAR format
4. Include follow-up probing questions for each main question
5. Use the template in [assets/question-bank-template.md](assets/question-bank-template.md) for output format
6. Run the generation script for structured output:
   ```bash
   # Option A: plain title
   uv run scripts/generate-questions.py --title "Senior Software Engineer" --level senior --industry tech

   # Option B: LinkedIn jobs URL (slug parsed automatically)
   uv run scripts/generate-questions.py --linkedin-url "https://www.linkedin.com/jobs/view/senior-software-engineer-at-google-1234567890"

   # Option C: preview what the URL parses to, without generating questions
   uv run scripts/generate-questions.py --linkedin-url "<url>" --parse-url-only

   # Option D: Traditional Chinese output (labels + universal-competency questions in 繁體中文)
   uv run scripts/generate-questions.py --title "Senior Software Engineer" --lang zh-TW
   ```

**Language**: Default is English. Pass `--lang zh-TW` to emit Traditional Chinese labels and question templates. All 10 categories that have question templates (engineering, product, design, marketing, sales, operations, finance, hr-people, customer-success, leadership + the research/legal/healthcare templates added later) are fully translated — zero fallback notes in Chinese mode. Keep competency names themselves in English (they're used as keys in interview records and reports, and translating them would break the record → report pipeline). `generate-report.py` also supports `--lang zh-TW` for Chinese report output.

**Chinese titles**: `--title` accepts Traditional Chinese job titles natively — e.g. `--title "資深後端工程師"` detects as engineering/senior, `--title "高級產品經理"` as product/manager, `--title "行銷主任"` as marketing/manager, `--title "技術長"` as engineering/vp (CTO), `--title "資深護理師"` as healthcare/senior. All 13 role categories and 7 seniority levels have Chinese keyword coverage. Combine with `--lang zh-TW` for a fully Chinese pipeline.

**Competency selection guidelines:**
- Map job title to one of 13 role categories: engineering / product / design / marketing / sales / operations / finance / hr-people / customer-success / research / legal / healthcare / leadership
- Adjust competencies by seniority: IC roles emphasize execution competencies; leadership roles (manager+) emphasize strategic and people competencies via injected leadership competencies (team-building / strategic-vision / performance-management / change-management)
- Include 1-2 role-specific competencies and 3-5 universal competencies

### Workflow 2: Conduct Interview Session

**Trigger**: User wants to conduct or simulate a behavioral interview.

**Preferred path (`conduct-interview.py`)**: For an agent-driven session, use the Workflow 2 runner. It parses the question bank markdown, tracks progress via the record's `responses` length (no hidden state), and keeps the bank and record in sync automatically. Supports both English and Chinese banks.

```bash
# 1. Start the session (creates record)
uv run scripts/conduct-interview.py --start \
    --bank question-bank.md --record interview.json \
    --candidate "Jane Doe" --role "Senior Software Engineer" \
    --interviewer "You"

# 2. Loop until complete: show next, capture answer, record with score
uv run scripts/conduct-interview.py --next --bank question-bank.md --record interview.json
uv run scripts/conduct-interview.py --respond --bank question-bank.md --record interview.json \
    --score 4 --star 1111 \
    --summary "Candidate described..." \
    --quote "The key sentence" \
    --notes "Strong ownership, weak on quantification"

# 3. Check progress any time
uv run scripts/conduct-interview.py --status --bank question-bank.md --record interview.json
```

1. Load the question bank (from Workflow 1 or user-provided)
2. Present questions one at a time with evaluation criteria
3. For each question:
   - Present the question and its competency context
   - Record the candidate's response (user provides notes or transcription)
   - Evaluate using STAR completeness: Did they describe Situation, Task, Action, Result?
   - Suggest follow-up probes for incomplete STAR elements
4. Track progress through the question bank

**Panel interviews**: When multiple interviewers each keep their own `interview.json`, merge them with `scripts/merge-interviews.py` before running Workflow 3. The merged record shows up in the report with a "Panel Disagreements" section if any competency had a score spread of 2+ across interviewers.

#### Where to store the responses

The interview record has **two valid storage formats**, and you need to pick one up front:

**Format A: JSON (required if you plan to run `generate-report.py`)**
Build the record directly with `scripts/record-interview.py` or drive it with `scripts/conduct-interview.py`. This is the format Workflow 3 consumes.

```bash
# Create the record once at the start of the interview
uv run scripts/record-interview.py --new \
    --candidate "Jane Doe" --role "Senior Software Engineer" \
    --interviewer "You" --output interview.json

# Add each response as you finish scoring it
uv run scripts/record-interview.py --add-response -i interview.json \
    --question "Tell me about..." --competency "problem-solving" \
    --score 4 --star "1111" \
    --summary "Candidate described..." \
    --quote "The key sentence from their answer" \
    --notes "Interviewer observations"
```

**Format B: Markdown (human-readable note-taking only)**
Use [assets/interview-record-template.md](assets/interview-record-template.md) when a human interviewer wants to write notes by hand during the session. This is NOT consumed by any script — you must convert the filled markdown into Format A before running Workflow 3.

**Conversion (markdown → JSON)**: Read the filled markdown, then for each question block call `record-interview.py --add-response` once with the fields extracted from the block.

**Recommendation**: If an agent is driving the interview, use Format A directly. Format B is for humans who find markdown easier to write live.

**Recording fields per question (applies to both formats)**:
```
question:   the exact question text presented
competency: the competency key (English, e.g. "problem-solving")
score:      1-5 integer
star:       presence of each of Situation/Task/Action/Result (4 booleans)
summary:    2-3 sentences capturing the response
quote:      a verbatim sentence the candidate said (highest-value field for the final report)
notes:      interviewer observations explaining the score
```

### Workflow 3: Generate Analysis Report

**Trigger**: User has completed an interview and wants a candidate report.

1. Collect all interview records from the session
2. Read [references/scoring-rubric.md](references/scoring-rubric.md) for evaluation criteria
3. For each competency, compute:
   - Average score across related questions
   - STAR completeness rate
   - Key strengths and concerns observed
4. Generate the report using [assets/report-template.md](assets/report-template.md)
5. Run the report generation script:
   ```bash
   uv run scripts/generate-report.py --input interview-record.json --output report.md
   ```

**Report sections:**
- Executive Summary: overall recommendation (Strong Hire / Hire / No Hire / Strong No Hire)
- Competency Breakdown: per-competency scores with evidence
- STAR Analysis: response quality patterns
- Strengths & Development Areas
- Hiring Recommendation with rationale

## Scoring Scale

| Score | Label | Description |
|-------|-------|-------------|
| 5 | Exceptional | Exceeds expectations with concrete, impactful examples |
| 4 | Strong | Clear STAR responses with meaningful results |
| 3 | Adequate | Complete STAR but lacks depth or impact |
| 2 | Below Average | Incomplete STAR, vague, or hypothetical responses |
| 1 | Insufficient | Cannot provide relevant examples |

## Gotchas

- **LinkedIn URL slug ≠ exact title**: The parsed title from a jobs URL slug is an approximation. Localized characters, abbreviations, or unusual role names may decode imperfectly. Always show the parsed result to the user and let them override with `--title`.
- **LinkedIn profile pages often need login**: If `WebFetch` returns a login wall instead of the profile, ask the user to paste the current role text directly.
- **LinkedIn titles vary wildly**: "Software Engineer" at a startup vs. FAANG implies very different competency expectations. Always ask for company context or team size if unclear.
- **Seniority mapping is ambiguous**: "Senior" means different things across companies. Use years of experience or scope of responsibility as secondary signals.
- **Cultural fit questions are not behavioral questions**: Keep questions focused on past behavior ("Tell me about a time..."), not hypotheticals ("What would you do if...").
- **One question per competency is not enough**: Use 2-3 questions per critical competency to avoid single-point-of-failure evaluation.
- **Follow-up probes are essential**: Candidates often give rehearsed surface answers. The probes reveal depth and authenticity.
- **Bilingual context**: When the interview is conducted in 中文, translate question stems but keep competency terms in English for consistency with HR systems.
- **Cultural adjustments**: When interviewing Taiwanese / East Asian candidates, Western behavioral frameworks can systematically mis-score candidates trained in humility and indirect communication (scoring "we" usage as weak ownership, scoring harmony-preserving conflict resolution as avoidance). Read [references/cultural-context.md](references/cultural-context.md) before scoring — it covers adjusted probes, reframing techniques, and Taiwan's 就業服務法第 5 條 protected-class list.
- **Company-specific interview styles**: Amazon's Leadership Principles, Google's Googleyness, Meta's impact-first culture, and Microsoft's Growth Mindset each shift what gets scored highest. For example, Google actually *rewards* "we" language (collaboration signal) while Amazon penalizes it (ownership signal). If the candidate is interviewing at one of these companies, read [references/company-interview-styles.md](references/company-interview-styles.md) and adjust the question bank and scoring lens accordingly.
- **Avoid anti-patterns**: Before generating a question bank or guiding an interview, skim [references/anti-patterns.md](references/anti-patterns.md). The most common mistakes (leading questions, hypotheticals, anchoring, halo effect) cost more than any single improvement you can add later. Apply the checklists at the bottom of that file before finalizing.

## Worked Examples

Before diving in, reading [examples/README.md](examples/README.md) gives you a complete picture of what this skill produces. Two end-to-end scenarios are included:
- **English**: Staff Backend Engineer (Jane Doe) — Strong Hire 4.00/5.00
- **繁體中文**: 資深產品經理 (林雅婷) — 錄用 Hire 3.78/5.00

Each scenario shows the full pipeline: question bank → filled interview record (with STAR assessments, quotes, notes) → final analysis report. If you're unsure what "good output" looks like, start there.

## Available Scripts

- **`scripts/generate-questions.py`** — Generate question bank from job title or LinkedIn URL. Run `--list-roles` / `--list-competencies` for options, `--help` for full flags. 72/72 competencies have templates (50 with 2 question variants, 22 with 1).
- **`scripts/conduct-interview.py`** — Workflow 2 runner: stateless session driver that parses a bank markdown file and walks through it one question at a time. Supports `--start`, `--next`, `--respond`, `--status`, `--list`. Works with both English and Chinese banks.
- **`scripts/record-interview.py`** — Build and validate interview record JSON. Supports `--new`, `--add-response`, `--validate`, `--export-markdown`.
- **`scripts/merge-interviews.py`** — Combine multiple panel interviewers' records into one. Validates candidate/role/level consistency, stamps `by` on each response, flags competencies where the score range across interviewers is ≥ 2 (shown in the report as "Panel Disagreements").
- **`scripts/generate-report.py`** — Produce candidate report from interview record. Supports markdown (default) and `--json` output, `--lang zh-TW` for Chinese, and renders a "Panel Disagreements" section when the record was produced by `merge-interviews.py`.
- **`scripts/eval-triggers.py`** — Validate and score the skill's trigger eval set at `evals/trigger_queries.json` (46 queries: 24 positive, 22 negative). Supports `--summary`, `--split`, and `--score RESULTS`. See [evals/README.md](evals/README.md) for the full description-optimization loop.
- **`scripts/smoke-test.sh`** — 93-item regression suite: SKILL.md format validation, byte-for-byte example reproducibility (English + Chinese), interview record validation, eval-triggers structure check, end-to-end pipeline integration tests (English + Chinese), conduct-interview session runner tests, merge-interviews panel tests, and ~50 role/seniority detection spot checks. Run this after any change. `--quiet` mode prints only failures.

All scripts use PEP 723 inline dependencies and require `uv` (or Python 3.10+ with standard library only).

## Quick Reference

| Task | Command |
|------|---------|
| Generate question bank (title) | `uv run scripts/generate-questions.py --title "TITLE" --level LEVEL` |
| Generate question bank (LinkedIn URL) | `uv run scripts/generate-questions.py --linkedin-url "https://linkedin.com/jobs/view/..."` |
| Generate question bank in 繁體中文 | `uv run scripts/generate-questions.py --title "TITLE" --lang zh-TW` |
| Preview LinkedIn URL parsing | `uv run scripts/generate-questions.py --linkedin-url URL --parse-url-only` |
| Start a new interview record | `uv run scripts/record-interview.py --new --candidate NAME --role TITLE --interviewer YOU --output record.json` |
| Add a response | `uv run scripts/record-interview.py --add-response -i record.json --question "..." --competency NAME --score N --star 1111 --summary "..."` |
| Validate a record | `uv run scripts/record-interview.py --validate record.json` |
| Export record as human-readable markdown | `uv run scripts/record-interview.py --export-markdown record.json --output record.md` |
| Drive an interview session (Workflow 2) | `uv run scripts/conduct-interview.py --start --bank bank.md --record iv.json --candidate NAME --role TITLE --interviewer YOU` |
| Show next question in session | `uv run scripts/conduct-interview.py --next --bank bank.md --record iv.json` |
| Record a response and advance | `uv run scripts/conduct-interview.py --respond --bank bank.md --record iv.json --score 4 --star 1111 --summary "..." --notes "..."` |
| Merge panel interviewers into one record | `uv run scripts/merge-interviews.py alex.json ming.json --output panel.json` |
| Generate report | `uv run scripts/generate-report.py --input record.json --output report.md` |
| Generate report in 繁體中文 | `uv run scripts/generate-report.py --input record.json --lang zh-TW --output report.md` |
| Competency lookup | Read `references/competency-matrix.md` |
| Question library (100+) | Read `references/question-library.md` |
| STAR / PARADE guide | Read `references/star-method.md` |
| Scoring rubric | Read `references/scoring-rubric.md` |
| Anti-patterns & common mistakes | Read `references/anti-patterns.md` |
| Cultural context (Taiwan / East Asia) | Read `references/cultural-context.md` |
| Company interview styles (Amazon LP, Google, Meta, MS) | Read `references/company-interview-styles.md` |
