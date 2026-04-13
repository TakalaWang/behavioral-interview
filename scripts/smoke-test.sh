#!/usr/bin/env bash
# smoke-test.sh — Run the full regression suite for the behavioral-interview skill.
#
# Checks:
#   1. SKILL.md frontmatter is valid per agentskills.io spec
#      (name format, description length, file size under 500 lines)
#   2. English example question bank regenerates byte-for-byte
#   3. English example report regenerates byte-for-byte
#   4. Chinese example question bank regenerates byte-for-byte
#   5. Chinese example report regenerates byte-for-byte
#   6. Both interview records validate
#   7. Eval trigger queries pass structural validation
#   8. Chinese title detection works (spot check)
#
# Usage:
#   bash scripts/smoke-test.sh          # from the skill root
#   bash scripts/smoke-test.sh --quiet  # only print failures
#
# Exit codes:
#   0 - All checks passed
#   1 - One or more checks failed
#
# Intended for use in optimization cycles: run this after any change to catch
# regressions early. The specific byte-for-byte diffs catch accidental output
# format drift, which has bitten this project twice before.

set -u  # treat unset vars as errors (but NOT -e — we want to track failures)

QUIET=0
if [ "${1:-}" = "--quiet" ]; then QUIET=1; fi

# Resolve skill root (parent dir of this script)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$SKILL_ROOT" || exit 1

PASS=0
FAIL=0
FAILURES=()

log() {
  if [ "$QUIET" -eq 0 ]; then echo "$@"; fi
}

check() {
  local name="$1"
  local result="$2"
  if [ "$result" = "pass" ]; then
    PASS=$((PASS + 1))
    log "  ✓ $name"
  else
    FAIL=$((FAIL + 1))
    FAILURES+=("$name")
    echo "  ✗ $name" >&2
  fi
}

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

log "=== 1. SKILL.md format ==="

python3 - <<'PY' > "$TMP/skill-check.txt" 2>&1
import re, sys
try:
    with open("SKILL.md") as f:
        content = f.read()
except FileNotFoundError:
    print("FAIL: SKILL.md not found")
    sys.exit(1)

# Line count
lines = content.count("\n")
if lines > 500:
    print(f"FAIL: SKILL.md is {lines} lines (limit 500)")
    sys.exit(1)
print(f"OK: {lines} lines")

# Frontmatter
m = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
if not m:
    print("FAIL: no YAML frontmatter")
    sys.exit(1)
fm = m.group(1)

# Required fields
for field in ["name:", "description:"]:
    if field not in fm:
        print(f"FAIL: missing {field}")
        sys.exit(1)

# Name format: lowercase alnum + hyphens, no leading/trailing/consecutive hyphens
name_m = re.search(r"^name:\s*(\S+)", fm, re.MULTILINE)
if not name_m:
    print("FAIL: name not parsed")
    sys.exit(1)
name = name_m.group(1)
if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", name):
    print(f"FAIL: name {name!r} does not match agentskills.io spec")
    sys.exit(1)
print(f"OK: name={name}")

# Description length check (max 1024 chars)
desc_m = re.search(
    r"description:\s*>?\s*\n?\s*(.*?)(?=\nlicense:|\nmetadata:|\ncompatibility:|\nallowed-tools:|\n---|$)",
    fm, re.DOTALL
)
if desc_m:
    desc = desc_m.group(1).strip()
    if len(desc) > 1024:
        print(f"FAIL: description is {len(desc)} chars (limit 1024)")
        sys.exit(1)
    print(f"OK: description={len(desc)} chars")
PY
if [ $? -eq 0 ]; then check "SKILL.md format" pass; else check "SKILL.md format" fail; cat "$TMP/skill-check.txt"; fi

log ""
log "=== 2-3. English example reproducibility ==="

python3 scripts/generate-questions.py --title "Staff Backend Engineer" --level staff --industry tech --output "$TMP/en-qbank.md" > /dev/null 2>&1
if diff -q examples/example-question-bank.md "$TMP/en-qbank.md" > /dev/null 2>&1; then
  check "English question bank byte-for-byte" pass
else
  check "English question bank byte-for-byte" fail
fi

python3 scripts/generate-report.py --input examples/example-interview-record.json --output "$TMP/en-report.md" > /dev/null 2>&1
if diff -q examples/example-report.md "$TMP/en-report.md" > /dev/null 2>&1; then
  check "English report byte-for-byte" pass
else
  check "English report byte-for-byte" fail
fi

log ""
log "=== 4-5. Chinese example reproducibility ==="

python3 scripts/generate-questions.py --title "資深產品經理" --lang zh-TW --output "$TMP/zh-qbank.md" > /dev/null 2>&1
if diff -q examples/example-question-bank-zh.md "$TMP/zh-qbank.md" > /dev/null 2>&1; then
  check "Chinese question bank byte-for-byte" pass
else
  check "Chinese question bank byte-for-byte" fail
fi

python3 scripts/generate-report.py --input examples/example-interview-record-zh.json --lang zh-TW --output "$TMP/zh-report.md" > /dev/null 2>&1
if diff -q examples/example-report-zh.md "$TMP/zh-report.md" > /dev/null 2>&1; then
  check "Chinese report byte-for-byte" pass
else
  check "Chinese report byte-for-byte" fail
fi

log ""
log "=== 6. Interview records validate ==="

if python3 scripts/record-interview.py --validate examples/example-interview-record.json > /dev/null 2>&1; then
  check "English interview record validates" pass
else
  check "English interview record validates" fail
fi

if python3 scripts/record-interview.py --validate examples/example-interview-record-zh.json > /dev/null 2>&1; then
  check "Chinese interview record validates" pass
else
  check "Chinese interview record validates" fail
fi

log ""
log "=== 7. Eval trigger queries validate ==="

if python3 scripts/eval-triggers.py --summary > "$TMP/eval.txt" 2>&1; then
  check "Eval trigger queries structure" pass
else
  check "Eval trigger queries structure" fail
  cat "$TMP/eval.txt"
fi

log ""
log "=== 8. End-to-end pipeline test ==="

# Exercise the full CLI flow: generate-questions → new record →
# add-response → validate → export-markdown → generate-report.
# Individual script tests (checks 2-7) catch reproducibility drift;
# this test catches integration issues where scripts can't talk to
# each other (e.g. record-interview produces JSON that generate-report
# can't consume).
E2E_BANK="$TMP/e2e-bank.md"
E2E_REC="$TMP/e2e-rec.json"
E2E_MD="$TMP/e2e-notes.md"
E2E_RPT="$TMP/e2e-report.md"

if python3 scripts/generate-questions.py \
    --title "Senior Software Engineer" --level senior --industry tech \
    --output "$E2E_BANK" > /dev/null 2>&1 && [ -s "$E2E_BANK" ]; then
  check "E2E: generate-questions produces non-empty bank" pass
else
  check "E2E: generate-questions produces non-empty bank" fail
fi

if python3 scripts/record-interview.py --new \
    --candidate "E2E Test" --role "Senior Software Engineer" --level senior \
    --interviewer "Smoke Test" --output "$E2E_REC" > /dev/null 2>&1 \
    && [ -s "$E2E_REC" ]; then
  check "E2E: --new creates valid record" pass
else
  check "E2E: --new creates valid record" fail
fi

if python3 scripts/record-interview.py --add-response -i "$E2E_REC" \
    --question "Tell me about a complex technical decision" \
    --competency "technical-decision-making" --score 4 --star "1111" \
    --summary "Described evaluating 3 options" \
    --quote "I built POCs first" --notes "Good method" > /dev/null 2>&1; then
  check "E2E: --add-response appends without error" pass
else
  check "E2E: --add-response appends without error" fail
fi

if python3 scripts/record-interview.py --validate "$E2E_REC" > /dev/null 2>&1; then
  check "E2E: --validate accepts the built record" pass
else
  check "E2E: --validate accepts the built record" fail
fi

if python3 scripts/record-interview.py --export-markdown "$E2E_REC" --output "$E2E_MD" > /dev/null 2>&1 \
    && [ -s "$E2E_MD" ]; then
  check "E2E: --export-markdown produces non-empty markdown" pass
else
  check "E2E: --export-markdown produces non-empty markdown" fail
fi

if python3 scripts/generate-report.py --input "$E2E_REC" --output "$E2E_RPT" > /dev/null 2>&1 \
    && [ -s "$E2E_RPT" ]; then
  check "E2E: generate-report produces non-empty report" pass
else
  check "E2E: generate-report produces non-empty report" fail
fi

if python3 scripts/generate-report.py --input "$E2E_REC" --json > "$TMP/e2e-rpt.json" 2>&1 \
    && python3 -c "import json; d=json.load(open('$TMP/e2e-rpt.json')); assert d['overall_score']==4 and d['recommendation']=='Strong Hire'" 2>/dev/null; then
  check "E2E: --json returns expected overall/recommendation" pass
else
  check "E2E: --json returns expected overall/recommendation" fail
fi

# --- zh-TW full pipeline: Chinese title → Chinese bank → Chinese record →
#     Chinese report. Tests that Chinese detection, localized templates,
#     Chinese content through the record, and zh-TW report rendering all
#     work together, not just in isolation.
E2E_ZH_BANK="$TMP/e2e-zh-bank.md"
E2E_ZH_REC="$TMP/e2e-zh-rec.json"
E2E_ZH_RPT="$TMP/e2e-zh-rpt.md"

if python3 scripts/generate-questions.py \
    --title "資深後端工程師" --lang zh-TW \
    --output "$E2E_ZH_BANK" > /dev/null 2>&1 \
    && grep -q "資深" "$E2E_ZH_BANK" \
    && grep -q "職能:" "$E2E_ZH_BANK"; then
  check "E2E zh-TW: Chinese question bank renders in Chinese" pass
else
  check "E2E zh-TW: Chinese question bank renders in Chinese" fail
fi

if python3 scripts/record-interview.py --new \
    --candidate "林測試" --role "資深後端工程師" --level senior \
    --interviewer "陳測試" --output "$E2E_ZH_REC" > /dev/null 2>&1 \
    && grep -q "林測試" "$E2E_ZH_REC"; then
  check "E2E zh-TW: --new accepts Chinese candidate/role/interviewer" pass
else
  check "E2E zh-TW: --new accepts Chinese candidate/role/interviewer" fail
fi

if python3 scripts/record-interview.py --add-response -i "$E2E_ZH_REC" \
    --question "請分享一次你解決複雜問題的經驗" \
    --competency "problem-solving" --score 4 --star "1111" \
    --summary "候選人描述了一次資料庫效能調優的經驗" \
    --quote "我先建立了 benchmark,再系統性地測試不同索引策略" \
    --notes "方法論清楚,量化結果具體" > /dev/null 2>&1; then
  check "E2E zh-TW: --add-response handles Chinese content" pass
else
  check "E2E zh-TW: --add-response handles Chinese content" fail
fi

if python3 scripts/generate-report.py --input "$E2E_ZH_REC" --lang zh-TW \
    --output "$E2E_ZH_RPT" > /dev/null 2>&1 \
    && grep -q "候選人面試分析報告" "$E2E_ZH_RPT" \
    && grep -q "錄用建議" "$E2E_ZH_RPT" \
    && grep -q "林測試" "$E2E_ZH_RPT"; then
  check "E2E zh-TW: report renders Chinese headers + Chinese content" pass
else
  check "E2E zh-TW: report renders Chinese headers + Chinese content" fail
fi

log ""
log "=== 9. conduct-interview.py (Workflow 2 runner) ==="

# Build a tiny synthetic bank with 2 questions so --start/--next/--respond/
# --status can all be exercised without a full bank regen.
CI_BANK="$TMP/ci-bank.md"
CI_REC="$TMP/ci-rec.json"
cat > "$CI_BANK" <<'BANK_EOF'
## Competency: problem-solving
### Q1: Test question one about problem solving.
**Purpose**: Evaluate problem-solving
**Look For**: Something specific

**Follow-Up Probes**:
1. First probe
2. Second probe
3. Third probe

### Q2: Test question two about problem solving.
**Purpose**: Evaluate problem-solving
**Look For**: Something else
BANK_EOF

if python3 scripts/conduct-interview.py --start --bank "$CI_BANK" --record "$CI_REC" \
    --candidate "CI Test" --role "CI Role" --interviewer "CI" > /dev/null 2>&1 \
    && [ -s "$CI_REC" ]; then
  check "conduct-interview: --start creates record" pass
else
  check "conduct-interview: --start creates record" fail
fi

if python3 scripts/conduct-interview.py --next --bank "$CI_BANK" --record "$CI_REC" 2>&1 \
    | grep -q "Question 1 of 2"; then
  check "conduct-interview: --next shows question 1 of 2" pass
else
  check "conduct-interview: --next shows question 1 of 2" fail
fi

if python3 scripts/conduct-interview.py --respond --bank "$CI_BANK" --record "$CI_REC" \
    --score 4 --star 1111 --summary "Good answer" --notes "Solid" > /dev/null 2>&1; then
  check "conduct-interview: --respond advances past q1" pass
else
  check "conduct-interview: --respond advances past q1" fail
fi

if python3 scripts/record-interview.py --validate "$CI_REC" > /dev/null 2>&1; then
  check "conduct-interview: record passes validation after respond" pass
else
  check "conduct-interview: record passes validation after respond" fail
fi

if python3 scripts/conduct-interview.py --status --bank "$CI_BANK" --record "$CI_REC" 2>&1 \
    | grep -q "1/2"; then
  check "conduct-interview: --status reports 1/2 progress" pass
else
  check "conduct-interview: --status reports 1/2 progress" fail
fi

log ""
log "=== 10. merge-interviews.py (panel merge) ==="

MI_A="$TMP/mi-a.json"
MI_B="$TMP/mi-b.json"
MI_PANEL="$TMP/mi-panel.json"
MI_RPT="$TMP/mi-rpt.md"

cat > "$MI_A" <<'JSON_EOF'
{
  "candidate": "Panel Test",
  "role": "Test Role",
  "level": "senior",
  "interviewer": "Alex",
  "date": "2026-04-13",
  "responses": [
    {"question": "q1", "competency": "ownership", "score": 4, "star": {"situation": true, "task": true, "action": true, "result": true}, "summary": "ok"},
    {"question": "q2", "competency": "code-quality", "score": 3, "star": {"situation": true, "task": true, "action": true, "result": false}, "summary": "meh"}
  ]
}
JSON_EOF
cat > "$MI_B" <<'JSON_EOF'
{
  "candidate": "Panel Test",
  "role": "Test Role",
  "level": "senior",
  "interviewer": "Ming",
  "date": "2026-04-14",
  "responses": [
    {"question": "q3", "competency": "debugging", "score": 5, "star": {"situation": true, "task": true, "action": true, "result": true}, "summary": "great"},
    {"question": "q4", "competency": "code-quality", "score": 5, "star": {"situation": true, "task": true, "action": true, "result": true}, "summary": "strong"}
  ]
}
JSON_EOF

if python3 scripts/merge-interviews.py "$MI_A" "$MI_B" --output "$MI_PANEL" > /dev/null 2>&1 \
    && [ -s "$MI_PANEL" ]; then
  check "merge-interviews: --output writes merged record" pass
else
  check "merge-interviews: --output writes merged record" fail
fi

if python3 -c "
import json
d = json.load(open('$MI_PANEL'))
assert d['panel'] == ['Alex', 'Ming'], f'panel={d[\"panel\"]}'
assert len(d['responses']) == 4, f'responses={len(d[\"responses\"])}'
assert all('by' in r for r in d['responses']), 'missing by field'
assert d['interviewer'] == 'Panel: Alex, Ming', f'interviewer={d[\"interviewer\"]}'
" 2>/dev/null; then
  check "merge-interviews: merged record shape correct" pass
else
  check "merge-interviews: merged record shape correct" fail
fi

if python3 -c "
import json
d = json.load(open('$MI_PANEL'))
assert len(d['disagreements']) == 1, f'disagreements={d[\"disagreements\"]}'
assert d['disagreements'][0]['competency'] == 'code-quality'
assert d['disagreements'][0]['range'] == 2.0
" 2>/dev/null; then
  check "merge-interviews: disagreement flagged (code-quality range 2)" pass
else
  check "merge-interviews: disagreement flagged (code-quality range 2)" fail
fi

if python3 scripts/record-interview.py --validate "$MI_PANEL" > /dev/null 2>&1; then
  check "merge-interviews: merged record passes validator" pass
else
  check "merge-interviews: merged record passes validator" fail
fi

if python3 scripts/generate-report.py --input "$MI_PANEL" --output "$MI_RPT" > /dev/null 2>&1 \
    && grep -q "Panel Disagreements" "$MI_RPT" \
    && grep -q "Panel: Alex, Ming" "$MI_RPT"; then
  check "merge-interviews: report shows Panel Disagreements section" pass
else
  check "merge-interviews: report shows Panel Disagreements section" fail
fi

# Consistency check: mismatched candidate must hard-fail.
cat > "$TMP/mi-conflict.json" <<'JSON_EOF'
{
  "candidate": "Different Person",
  "role": "Test Role",
  "interviewer": "Sam",
  "date": "2026-04-15",
  "responses": []
}
JSON_EOF
if ! python3 scripts/merge-interviews.py "$MI_A" "$TMP/mi-conflict.json" --output "$TMP/should-not-exist.json" > /dev/null 2>&1 \
    && [ ! -f "$TMP/should-not-exist.json" ]; then
  check "merge-interviews: rejects candidate mismatch" pass
else
  check "merge-interviews: rejects candidate mismatch" fail
fi

log ""
log "=== 11. Detection spot checks ==="

# Spot check key role/seniority detection cases (regression guards)
declare -a CASES=(
  "Senior Software Engineer|engineering|senior"
  "VP of Engineering|engineering|vp"
  "Director of Product|product|director"
  "資深後端工程師|engineering|senior"
  "高級產品經理|product|manager"
  "Senior Accountant|finance|senior"
  "HR Business Partner|hr-people|mid"
  "Customer Success Manager|customer-success|manager"
  "Research Scientist|research|mid"
  "資深研究員|research|senior"
  "Senior Data Scientist|engineering|senior"
  "General Counsel|legal|vp"
  "法務經理|legal|manager"
  "Registered Nurse|healthcare|mid"
  "資深護理師|healthcare|senior"
  "Staff Nurse|healthcare|mid"
  "Staff Backend Engineer|engineering|staff"
  "Clinical Trial Manager|leadership|manager"
  "Senior PM|product|senior"
  "PM, Growth & Experimentation|product|mid"
  "Impersonator|operations|mid"
  "Tech Lead|engineering|manager"
  "Team Lead|leadership|manager"
  "Associate Professor|research|senior"
  "Assistant Professor|research|mid"
  "副教授|research|senior"
  "Associate Engineer|engineering|junior"
  "Senior SWE|engineering|senior"
  "SDE II|engineering|mid"
  "Swedish Designer|design|mid"
  "Financial Analyst|finance|mid"
  "Senior Financial Analyst|finance|senior"
  "Data Analyst|operations|mid"
  "Founder|leadership|vp"
  "創辦人|leadership|vp"
  "Founding Engineer|engineering|mid"
  "Revenue Operations Manager|operations|manager"
  "Revenue Manager|sales|manager"
  "Chief Revenue Officer|sales|vp"
  "People Operations Manager|hr-people|manager"
  "People Ops Lead|hr-people|manager"
  "Operations Manager|operations|manager"
  "CFO|finance|vp"
  "CHRO|hr-people|vp"
  "Chief Technology Officer|engineering|vp"
  "Chief Operating Officer|operations|vp"
  "Jr. Developer|engineering|junior"
  "Dir of Engineering|engineering|director"
  "Indirect Tax Manager|leadership|manager"
  "Eng. Manager|engineering|manager"
  "Sr Eng|engineering|senior"
  "Prod Mgr|product|manager"
  "Strength Coach|operations|mid"
  "Productivity Expert|operations|mid"
  "技術長|engineering|vp"
  "產品長|product|vp"
  "人資長|hr-people|vp"
  "法務長|legal|vp"
  "High School Teacher|research|mid"
  "資深老師|research|senior"
  "Preacher|operations|mid"
  "CTO|engineering|vp"
  "General Manager|leadership|manager"
)

for case in "${CASES[@]}"; do
  IFS='|' read -r title expected_cat expected_lvl <<< "$case"
  output=$(python3 scripts/generate-questions.py --title "$title" 2>&1 | grep -E "Role Category|Seniority Level")
  actual_cat=$(echo "$output" | grep "Role Category" | sed 's/.*: //')
  actual_lvl=$(echo "$output" | grep "Seniority Level" | sed 's/.*: //')
  if [ "$actual_cat" = "$expected_cat" ] && [ "$actual_lvl" = "$expected_lvl" ]; then
    check "Detect: $title → $expected_cat/$expected_lvl" pass
  else
    check "Detect: $title → expected $expected_cat/$expected_lvl, got $actual_cat/$actual_lvl" fail
  fi
done

log ""
log "=== Summary ==="
echo "Passed: $PASS"
if [ $FAIL -gt 0 ]; then
  echo "Failed: $FAIL" >&2
  echo "" >&2
  echo "Failed checks:" >&2
  for f in "${FAILURES[@]}"; do
    echo "  - $f" >&2
  done
  exit 1
fi
echo "All checks passed."
exit 0
