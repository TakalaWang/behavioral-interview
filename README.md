# behavioral-interview

An Agent Skill for generating tailored behavioral interview question banks, conducting structured interview sessions, and producing candidate analysis reports — from a job title, a LinkedIn URL, or pasted profile text.

Built to the [agentskills.io specification](https://agentskills.io/specification) — compatible with Claude Code, Cursor, OpenCode, and any other skills-capable agent.

## What it does

Three core workflows:

1. **Generate** a role-specific behavioral interview question bank from a job title, LinkedIn job URL, or seniority level
2. **Record** interview responses in a structured JSON format with STAR-method assessment
3. **Analyze** the recorded responses and produce a candidate evaluation report with a hiring recommendation

All three workflows support **English and Traditional Chinese (繁體中文)**. Chinese job titles like `資深後端工程師`, `行銷主任`, `技術長`, `資深護理師` are detected natively — no manual translation needed.

## Highlights

- **13 role categories**: engineering, product, design, marketing, sales, operations, finance, hr-people, customer-success, research, legal, healthcare, leadership
- **7 seniority levels**: junior, mid, senior, staff, manager, director, vp — auto-detected from the title or overridable via `--level`
- **Full C-suite coverage**: CEO/CFO/CTO/CPO/CMO/COO/CRO/CHRO in English + 執行長/財務長/技術長/產品長/行銷長/營運長/人資長/法務長 in 繁體中文
- **LinkedIn integration**: parses jobs URL slugs (`linkedin.com/jobs/view/...`) and has documented guidance for profile URL/text handling
- **Comprehensive validation**: every script validates input types, date formats (ISO 8601 YYYY-MM-DD), seniority levels, and file paths — no Python tracebacks leak to users
- **82-item smoke test**: reproducibility checks, end-to-end CLI integration (English + Chinese), and 50+ detection spot checks

## Installation

Place this directory inside your agent's skills folder:

- **Claude Code**: `~/.claude/skills/behavioral-interview/` or `.claude/skills/behavioral-interview/` in a project
- **OpenCode**: `~/.config/opencode/skills/behavioral-interview/`
- **Cursor**: see [Cursor skills docs](https://cursor.com/docs/context/skills)

See each client's docs for the exact skills directory location.

## Requirements

- Python 3.10 or later (only the standard library is used)
- Optional: [`uv`](https://docs.astral.sh/uv/) for running scripts via PEP 723 inline metadata
- `bash` for running `scripts/smoke-test.sh`

## Project structure

```
behavioral-interview/
├── SKILL.md                              # Core agent instructions (~270 lines)
├── README.md                             # This file
├── LICENSE                               # MIT
├── scripts/
│   ├── generate-questions.py             # Generate question bank (title / URL / --lang zh-TW)
│   ├── _templates_extra.py               # Q2 variants + gap-fill templates (auto-loaded)
│   ├── conduct-interview.py              # Workflow 2 session runner (stateless, en/zh)
│   ├── record-interview.py               # Build / validate / export interview records
│   ├── merge-interviews.py               # Merge panel interviewers into one record
│   ├── generate-report.py                # Produce analysis report (markdown + JSON, en/zh-TW)
│   ├── eval-triggers.py                  # Validate + score skill trigger eval set
│   └── smoke-test.sh                     # 93-item regression suite
├── references/
│   ├── competency-matrix.md              # Role-based competency framework
│   ├── question-library.md               # 100+ categorized questions
│   ├── star-method.md                    # STAR + PARADE evaluation guide
│   ├── scoring-rubric.md                 # 1-5 scoring anchors + calibration examples
│   ├── anti-patterns.md                  # 20 common interview mistakes + checklists
│   ├── cultural-context.md               # Taiwan / East Asia cultural adjustments
│   └── company-interview-styles.md       # Amazon LP, Google Googleyness, Meta, Microsoft
├── assets/
│   ├── question-bank-template.md         # Structure reference for question bank output
│   ├── interview-record-template.md      # Structure reference for interview records
│   └── report-template.md                # Structure reference for final report
├── examples/
│   ├── README.md                         # Walkthrough of both worked examples
│   ├── example-question-bank.md          # English: Staff Backend Engineer
│   ├── example-interview-record.json     # English: 10 responses with STAR assessment
│   ├── example-report.md                 # English: Strong Hire (4.00/5.00)
│   ├── example-question-bank-zh.md       # 繁體中文: 資深產品經理
│   ├── example-interview-record-zh.json  # 繁體中文: 9 responses
│   └── example-report-zh.md              # 繁體中文: 錄用 (Hire) 3.78/5.00
└── evals/
    ├── README.md                         # Description-optimization workflow
    └── trigger_queries.json              # 46 queries (24 positive / 22 negative, 15 中文)
```

## Quick start

### English flow

```bash
# 1. Generate a question bank
uv run scripts/generate-questions.py --title "Senior Software Engineer" \
    --level senior --industry tech --output question-bank.md

# 2. Create a new interview record
uv run scripts/record-interview.py --new \
    --candidate "Jane Doe" --role "Senior Software Engineer" \
    --level senior --interviewer "You" --output jane-interview.json

# 3. Add responses as you conduct the interview
uv run scripts/record-interview.py --add-response -i jane-interview.json \
    --question "Tell me about a complex technical decision..." \
    --competency "technical-decision-making" \
    --score 4 --star "1111" \
    --summary "Evaluated 3 database options with POCs" \
    --quote "I built a proof of concept for three options before recommending" \
    --notes "Clear methodology, quantified impact"

# 4. Validate the record
uv run scripts/record-interview.py --validate jane-interview.json

# 5. Generate the analysis report
uv run scripts/generate-report.py --input jane-interview.json --output jane-report.md
```

### 繁體中文流程 (Taiwan HR)

```bash
# 1. 以中文職稱產生中文題庫
uv run scripts/generate-questions.py --title "資深產品經理" --lang zh-TW \
    --output 題庫.md

# 2. 建立中文記錄(候選人/面試官姓名可直接用中文)
uv run scripts/record-interview.py --new \
    --candidate "林雅婷" --role "資深產品經理" --level manager \
    --interviewer "陳志強" --output 面試記錄.json

# 3. 新增回應(question/summary/quote/notes 可以是中文)
uv run scripts/record-interview.py --add-response -i 面試記錄.json \
    --question "請分享一次你解決複雜問題的經驗" \
    --competency "problem-solving" --score 4 --star "1111" \
    --summary "候選人描述 B2B 儀表板 MAU 下滑的根因調查" \
    --quote "大家都在討論功能要加什麼,沒人問過使用者是不是同一批人"

# 4. 產出中文報告
uv run scripts/generate-report.py --input 面試記錄.json --lang zh-TW \
    --output 面試報告.md
```

### LinkedIn URL 輸入

```bash
# Jobs URL: parses title + company directly from the slug, no network fetch
uv run scripts/generate-questions.py \
    --linkedin-url "https://www.linkedin.com/jobs/view/senior-software-engineer-at-google-1234567890"
```

For LinkedIn profile URLs or pasted profile text, see `SKILL.md` → Workflow 1 → "LinkedIn profile text parsing".

## How agents use it

When a user mentions behavioral interviews, hiring, candidate evaluation, STAR-method preparation, or shares a LinkedIn URL, the agent reads `SKILL.md` and follows one of three workflows:

1. **Question-bank generation**: User provides a job title / LinkedIn URL / pasted profile text → agent runs `generate-questions.py` (or synthesizes from references if a custom competency set is needed). Coverage: 72/72 competencies have templates (50 with 2 question variants, 22 with 1).
2. **Interview recording**: Agent drives the session with `conduct-interview.py` (stateless --next/--respond loop) or builds a record manually with `record-interview.py --add-response`. For panel interviews, each interviewer keeps their own record; agent merges them with `merge-interviews.py` before reporting.
3. **Report generation**: Agent runs `generate-report.py` to produce the final candidate analysis (markdown for sharing, `--json` for programmatic consumption). Panel records automatically get a "Panel Disagreements" section when score spread ≥ 2.

The skill's `description` field in `SKILL.md` frontmatter has been tuned against 46 eval queries in `evals/trigger_queries.json` to fire reliably on interviewer-side requests and stay silent for candidate-side prep, resume writing, performance reviews of existing employees, exit interviews, user research interviews, and media interviews.

## Scoring model

- 1-5 per-question scale with specific behavioral anchors and concrete calibration examples (see `references/scoring-rubric.md`)
- Average per competency → overall recommendation:
  - ≥ 4.0 → **Strong Hire** / 強力錄用
  - 3.5-3.9 → **Hire** / 錄用
  - 3.0-3.4 → **Lean Hire** / 傾向錄用
  - 2.5-2.9 → **Lean No Hire** / 傾向不錄用
  - < 2.5 → **No Hire** / 不錄用
- **Override**: any single competency scoring < 2.0 triggers **No Hire** regardless of the overall average

## Running tests

```bash
bash scripts/smoke-test.sh          # Full 93-check regression suite
bash scripts/smoke-test.sh --quiet  # Only print failures
```

Includes SKILL.md format validation, byte-for-byte example reproducibility (English + Chinese), interview record validation, eval trigger query structure, English E2E pipeline (7 steps), Chinese E2E pipeline (4 steps), and 50+ role/seniority detection spot checks.

## License

MIT
