# behavioral-interview

An Agent Skill for generating tailored behavioral interview question banks, conducting structured interview sessions, and producing candidate analysis reports — all from a single LinkedIn job title input.

Built to the [agentskills.io specification](https://agentskills.io/specification) — compatible with Claude Code, Cursor, OpenCode, and any other skills-capable agent.

## What it does

Given a job title (typically from a LinkedIn profile), this skill helps an agent:

1. **Generate** a role-specific behavioral interview question bank based on the candidate's seniority, industry, and required competencies
2. **Record** interview responses in a structured JSON format using STAR method assessment
3. **Analyze** the recorded responses and produce a candidate evaluation report with hiring recommendation

## Installation

Place this directory inside your agent's skills folder. For example:

- **Claude Code**: `~/.claude/skills/behavioral-interview/` or `.claude/skills/behavioral-interview/` in a project
- **OpenCode**: `~/.config/opencode/skills/behavioral-interview/`
- **Cursor**: see [Cursor skills docs](https://cursor.com/docs/context/skills)

See each client's docs for the exact skills directory location.

## Requirements

- Python 3.10 or later (only the standard library is used)
- Optional: [`uv`](https://docs.astral.sh/uv/) for running scripts via PEP 723 inline metadata

## Project structure

```
behavioral-interview/
├── SKILL.md                              # Core agent instructions
├── README.md                             # This file
├── scripts/
│   ├── generate-questions.py             # Generate question bank from job title
│   ├── record-interview.py               # Build & validate interview records
│   └── generate-report.py                # Produce analysis report
├── references/
│   ├── competency-matrix.md              # Role-based competency framework
│   ├── star-method.md                    # STAR + PARADE evaluation guide
│   ├── scoring-rubric.md                 # 1-5 scoring anchors
│   └── question-library.md               # 100+ categorized questions
└── assets/
    ├── question-bank-template.md         # Question bank output template
    ├── interview-record-template.md      # Interview record template
    └── report-template.md                # Final report template
```

## Quick start

```bash
# 1. Generate a question bank for a role
uv run scripts/generate-questions.py --title "Senior Software Engineer" \
    --level senior --industry tech --output question-bank.md

# 2. Create a new interview record
uv run scripts/record-interview.py --new \
    --candidate "Jane Doe" --role "Senior Software Engineer" \
    --interviewer "You" --output jane-interview.json

# 3. Add responses as you conduct the interview
uv run scripts/record-interview.py --add-response -i jane-interview.json \
    --question "Tell me about a complex technical decision..." \
    --competency "technical-decision-making" \
    --score 4 --star "1111" \
    --summary "Evaluated 3 database options with POCs" \
    --notes "Clear methodology, quantified impact"

# 4. Validate the record
uv run scripts/record-interview.py --validate jane-interview.json

# 5. Generate the analysis report
uv run scripts/generate-report.py --input jane-interview.json --output jane-report.md
```

## How agents use it

When a user mentions behavioral interviews, hiring, candidate evaluation, or STAR-method preparation, the agent reads `SKILL.md` and follows one of three workflows:

1. **Question-bank generation**: User provides a job title → agent runs `generate-questions.py` or synthesizes from `references/competency-matrix.md` + `references/question-library.md`
2. **Interview recording**: Agent walks through questions, records STAR assessments via `record-interview.py`
3. **Report generation**: Agent runs `generate-report.py` to produce the final candidate analysis

## Scoring model

- 1-5 per-question scale with specific behavioral anchors (see `references/scoring-rubric.md`)
- Average per competency → overall recommendation:
  - ≥ 4.0 → **Strong Hire**
  - 3.5-3.9 → **Hire**
  - 3.0-3.4 → **Lean Hire**
  - 2.5-2.9 → **Lean No Hire**
  - < 2.5 → **No Hire**
- Override: any critical competency scoring < 2.0 triggers **No Hire** regardless of average

## License

MIT
