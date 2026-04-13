# Candidate Interview Analysis Report

*Template matching the exact output of `scripts/generate-report.py`. An agent writing a report manually (without the script) should produce this structure. An agent reviewing / editing script output can use this as a reference for the fields.*

*For fully-populated real examples see `examples/example-report.md` (English) or `examples/example-report-zh.md` (繁體中文).*

## Overview
| Field | Value |
|---|---|
| **Candidate** | [Name from `candidate`] |
| **Target Role** | [from `role`] |
| **Seniority Level** | [from `level`] |
| **Interview Date** | [from `date`, YYYY-MM-DD] |
| **Interviewer(s)** | [from `interviewer`] |
| **Overall Score** | [X.XX / 5.00 — mean of all response scores] |
| **Recommendation** | **[Strong Hire / Hire / Lean Hire / Lean No Hire / No Hire]** |

## Executive Summary

[Generated as a single paragraph. The script composes it from: "{candidate} interviewed for the {role} position ({level} level). Demonstrated strength in: {strengths}. Areas of concern include: {concerns}. Overall average score: {avg}/5.00." In zh-TW mode the whole sentence is localized.]

## Competency Breakdown

*Sorted by average score, descending — strengths visible first.*

### [competency-key] — [X.XX]/5.00 [star-rating ★★★★☆]
**Questions asked**: [count]
**Range**: [min] - [max]
**STAR completeness**: [NN%]

**Key Evidence**:
- **Q**: [question text from the record]
  **Score**: [1-5]/5 — [summary text]
  > "[verbatim quote from the record, if present]"
  *Notes*: [interviewer notes explaining the score]

### [next-competency-key] — [X.XX]/5.00 [stars]
[Repeat the same structure for every competency, sorted by score descending...]

## STAR Response Quality Analysis

| Metric | Value |
|---|---|
| **Total Responses Analyzed** | [N — count of responses with `star` field] |
| **Complete STAR Rate** | [NN%] |
| **Strongest Element** | [situation/task/action/result] (NN%) |
| **Weakest Element** | [situation/task/action/result] (NN%) |

**Element-by-element breakdown**:
- **Situation**: [NN%]
- **Task**: [NN%]
- **Action**: [NN%]
- **Result**: [NN%]

## Strengths

*Only emitted if at least one competency averages ≥ 4.0.*

**[competency-key]** ([X.X]/5.0)
- Evidence: [summary from the top-scoring response in this competency]

## Development Areas

*Only emitted if at least one competency averages < 3.0.*

**[competency-key]** ([X.X]/5.0)
- Concern: [notes from the lowest-scoring response, falling back to summary if notes is empty]

## Hiring Recommendation

**Recommendation: [Strong Hire / Hire / Lean Hire / Lean No Hire / No Hire]**

**Rationale**: [One sentence generated from a fixed mapping based on overall average, or a dynamic "Critical failure in: [competencies]" for the override path.]

**Suggested Next Steps**:
- [ ] [Varies by recommendation — see below]
- [ ] ...

### Next-steps mapping (from the script)

| Recommendation | Next steps |
|---|---|
| Strong Hire / Hire | Proceed to next interview round / Conduct reference checks / (if concerns exist) Validate concerns in: [list] |
| Lean Hire | Additional interview to explore development areas / Team debrief on fit |
| Lean No Hire / No Hire | Share specific feedback with recruiting / Consider for other roles if applicable |

---

*Report generated from behavioral interview data. Combine with other assessment methods (technical, reference, etc.) for final hiring decision.*

## Scoring thresholds (for agents)

The recommendation is computed mechanically by `compute_recommendation()`:

| Overall avg | Label |
|---|---|
| ≥ 4.0 | Strong Hire |
| 3.5-3.9 | Hire |
| 3.0-3.4 | Lean Hire |
| 2.5-2.9 | Lean No Hire |
| < 2.5 | No Hire |

**Override**: if any single competency's average score is < 2.0, the recommendation is forced to **No Hire** regardless of the overall average, and the rationale becomes "Critical failure in: [those competencies]".

## Field sources (for agents)

| Template field | JSON source |
|---|---|
| Candidate / Target Role / Seniority Level / Interview Date / Interviewer(s) | Top-level record fields (`candidate`, `role`, `level`, `date`, `interviewer`) |
| Overall Score | `mean(responses[].score)` |
| Competency Breakdown rows | Grouped by `responses[].competency`, sorted by group avg desc |
| Key Evidence per response | `question`, `score`, `summary`, `quote`, `notes` from each response |
| STAR Response Quality | Computed from `responses[].star.*` boolean flags |
| Strengths | Competencies with avg score ≥ 4.0 |
| Development Areas | Competencies with avg score < 3.0 |
| Recommendation | `compute_recommendation(overall_avg, comp_scores)` |

*Sections that the TEMPLATE intentionally does NOT include (because the script does not produce them): "Questions Asked" list per competency, "Assessment" paragraph per competency, "Follow-Up Response Quality" metric, "Risk Assessment" table. These were in an earlier template version but had no home in the JSON pipeline — removing them keeps the template and script in sync.*
