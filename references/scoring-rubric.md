# Scoring Rubric

## Per-Question Scoring (1-5)

### 5 — Exceptional
- Complete STAR with rich, specific detail
- Clear personal ownership of actions and results
- Quantifiable, meaningful impact demonstrated
- Self-awareness and learning articulated
- Response directly maps to competency at or above target level

### 4 — Strong
- Complete STAR with good specificity
- Clear individual contribution
- Positive outcome described, some quantification
- Demonstrates competency at target level
- Minor gaps in depth or impact

### 3 — Adequate
- STAR mostly complete (1 element may be thin)
- Individual role is clear but actions lack specificity
- Outcome positive but vaguely described
- Demonstrates competency at basic level
- Needs follow-up probes to fill gaps

### 2 — Below Average
- STAR incomplete (2+ elements missing or vague)
- Relies heavily on "we" with unclear individual role
- Outcome unclear or disconnected from actions
- Competency only partially demonstrated
- Hypothetical elements mixed in

### 1 — Insufficient
- Cannot provide a relevant example
- Response is entirely hypothetical
- No clear connection to competency
- Contradictions or major inconsistencies
- Switches topics or examples repeatedly

## Overall Competency Rating

For each competency (averaged across 2-3 questions):

| Range | Rating | Meaning |
|---|---|---|
| 4.5-5.0 | Exceptional | Exceeds level expectations |
| 3.5-4.4 | Strong | Meets level expectations well |
| 2.5-3.4 | Adequate | Meets minimum expectations |
| 1.5-2.4 | Below | Does not meet expectations |
| 1.0-1.4 | Insufficient | Significant concern |

## Hiring Recommendation Matrix

| Overall Average | Recommendation | Criteria |
|---|---|---|
| ≥ 4.0 | **Strong Hire** | Consistently exceeds expectations across competencies |
| 3.5-3.9 | **Hire** | Meets expectations with some strengths |
| 3.0-3.4 | **Lean Hire** | Meets minimum bar, development areas identified |
| 2.5-2.9 | **Lean No Hire** | Below bar in key areas, some positives |
| < 2.5 | **No Hire** | Does not meet minimum expectations |

### Override Conditions
- **Critical competency failure**: If any competency rated "Insufficient" in a critical area (role-specific), recommend No Hire regardless of average
- **Red flags**: Integrity concerns, inconsistencies, or deceptive indicators should trigger No Hire regardless of scores
- **Exceptional strength**: Outstanding performance in a high-impact competency may offset weaknesses in less critical areas

## Bias Mitigation

Three different classes of bias can distort behavioral interview scoring. Each class has its own countermeasures, and they're documented across three files — use this section as a navigation hub.

### 1. Cognitive biases during scoring

These are the "in-the-moment" thinking errors interviewers make while evaluating a single response or integrating scores across a session.

- **Halo effect**: one strong answer inflates scores on unrelated competencies
- **Recency bias**: the last 15 minutes drive the final rating
- **Contrast effect**: scoring relative to the previous candidate instead of the role bar
- **Confirmation bias**: looking for evidence that matches the resume's story
- **Anchoring**: deciding hire/no-hire in the first 5 minutes then confirming it

**Countermeasure**: See [anti-patterns.md](anti-patterns.md) section C (Scoring Anti-Patterns) for concrete fixes for each. Key technique: score each competency independently and write down the rationale *before* computing an overall.

### 2. Cultural bias against communication style

Western behavioral frameworks penalize communication patterns that are culturally normal in many East Asian contexts — humble language, collective ("we") framing, harmony-preserving conflict resolution, and reluctance to discuss failure directly.

**Countermeasure**: See [cultural-context.md](cultural-context.md) for Taiwan-specific adjusted probes, reframing techniques, and guidance on separating *culturally-trained indirectness* from *actual competency gaps*. This is the most important read for Taiwan HR users.

### 3. Demographic / protected-class bias

This is the hardest to self-detect because it operates below conscious awareness. Research shows interviewers rate the *same* answer differently when told the speaker has a different age, gender, accent, or name.

**Common manifestations**:
- **Assertiveness double-bind**: men scored as "confident", women giving the same answer scored as "aggressive" or "abrasive"
- **Parenting assumption**: assumptions about a female candidate's commitment based on family status (illegal to ask about in most jurisdictions including Taiwan's 就業服務法第 5 條)
- **Accent / name bias**: treating non-native speakers as less competent on unrelated dimensions
- **Age bias**: expecting senior candidates to be less "coachable", or junior candidates to lack gravitas
- **Appearance halo**: rating more attractive candidates higher on unrelated traits
- **Alma mater halo**: inflating scores for prestigious schools regardless of answer quality

**Self-check questions** (ask yourself AFTER scoring, before finalizing):

- [ ] **Gender swap**: If this candidate were a different gender giving the exact same answer, would I score it the same? Would I describe assertiveness with the same words?
- [ ] **Resume swap**: If I'd seen a different resume first, would my anchor change?
- [ ] **Accent/name swap**: Am I downweighting content because of how fluently it's delivered?
- [ ] **Age swap**: Would I expect different things from this answer if the candidate were 10 years older/younger?
- [ ] **Prestige swap**: Would a candidate from a less-prestigious school get the same score for this answer?
- [ ] **Protected categories**: Have I avoided any topics in [cultural-context.md](cultural-context.md) § 7 (marriage, children, age, zodiac, appearance, etc.)?

**Structural countermeasures**:
1. **Pre-score before the debrief**: Interviewers write per-competency scores BEFORE group discussion. This prevents the first voice from anchoring everyone.
2. **Standardized question banks**: Use the same questions for every candidate at a given role/level (generate-questions.py provides this automatically).
3. **Blind initial review**: If possible, have one interviewer review candidate responses without seeing name/photo/school.
4. **Diverse interviewer panels**: Reduces the "affinity bias" risk of interviewers preferring candidates like themselves.
5. **Quarterly calibration sessions**: Compare scores across interviewers and look for systematic patterns (see Inter-rater calibration section below).
6. **Document reasoning**: Written rationales make patterns visible — if all low-scored candidates happen to share a demographic, that's a red flag worth investigating.

### Legacy pre-score checklist (keep running this)

Before finalizing individual scores, ask yourself:
- [ ] Am I scoring based on the content of answers, not delivery style?
- [ ] Have I adjusted my expectations for the candidate's experience level?
- [ ] Am I evaluating against the role requirements, not against other candidates?
- [ ] Have I considered cultural communication differences?
- [ ] Would I score this answer the same way if a different person gave it?
- [ ] Am I giving appropriate weight to learning/growth examples vs. success-only stories?

## Calibration Examples

The 1-5 scale is easy to describe in the abstract but hard to apply in the moment. These examples show what different scores *actually look like* for the same question. Use them as calibration anchors when you find yourself unsure whether an answer is a 3 or a 4.

### Canonical question
> **"Tell me about a professional disagreement you had with a colleague or manager. How did it play out?"**
> (Competency: `conflict-resolution`)

### Score 5 — Exceptional

**Response**:
> "Our EM wanted to cut the integration-test tier from the release pipeline to hit a deadline. I disagreed because we'd just spent two months recovering from a production incident that integration tests would have caught. I asked for 15 minutes 1-on-1 rather than pushing back in the group meeting. I came prepared with three data points: the 2023 incident's resolution cost, the delta in deploy success rate before and after we'd added the tests, and two alternative ways to hit the deadline without cutting tests. We landed on option two — parallelizing the tests across runners, which cut their runtime from 40 min to 11 min. We kept the tests, hit the deadline, and the EM later used this as a case study for 'how to push back constructively.'"

**Why this is a 5**:
- **Situation**: concrete (EM wanted to cut integration tests for a specific deadline)
- **Task**: clear personal ownership (I disagreed)
- **Action**: multi-step (private 1-on-1, came with data, proposed alternatives)
- **Result**: quantified outcome (40→11 min, tests kept, deadline hit), plus third-party validation
- **Maturity**: didn't push back in a group setting, brought data instead of opinion
- **Self-awareness**: acknowledged deadline pressure was legitimate

### Score 3 — Adequate

**Response**:
> "I had a disagreement with a designer on a project. We both had strong opinions on how the homepage flow should work. I thought we should prioritize signup conversion; she thought we should prioritize the product demo. We talked about it a lot and eventually compromised on a hybrid approach. The launch went okay."

**Why this is a 3**:
- **Situation**: vague (which project? when? what kind of designer?)
- **Task**: clear but not specific (different opinions on homepage flow)
- **Action**: stated but not detailed ("talked about it a lot" — what did you try? any evidence-gathering? any third party involved?)
- **Result**: weak ("went okay" — no metrics, no quantification, no lesson learned)
- **Probes would help**: a good interviewer should ask "what specifically did you do?" and "how did you measure that it went okay?" before finalizing

### Score 1 — Insufficient

**Response**:
> "Uh, I don't really have disagreements at work? I try to get along with everyone. If I ever disagree with something I usually just go with the team's decision because I think harmony is important. I guess once I disagreed with my manager about a design choice but I just deferred to him because he had more experience."

**Why this is a 1**:
- **Situation**: hypothetical or absent ("if I ever disagree..." vs. a concrete past example)
- **Task**: avoided entirely (deferred without engaging)
- **Action**: none (went with the team without articulating why or examining trade-offs)
- **Result**: none (no outcome, no learning)
- **Critical concern**: suggests discomfort with disagreement in general, not just a poor example. Probe carefully — cultural framing may be at play (see `cultural-context.md`), but even with cultural framing the candidate should be able to describe *one* instance of constructive disagreement. If they can't, that's a real signal at mid+ level.

### Notes on using these anchors

1. **Don't memorize the exact phrasings** — memorize the *pattern* (specific situation + clear individual action + quantified result + self-awareness).
2. **These are calibration anchors, not templates** — candidates won't answer in exactly this structure, and you shouldn't grade on structure.
3. **Re-calibrate quarterly** — if everyone on your team starts scoring 4s, run a calibration session where you all score the same recorded response independently and compare.
4. **Culture-adjusted calibration**: the Score 1 example above could be higher if the candidate is culturally trained toward harmony-preservation. Probe to distinguish *avoidance* from *culturally-trained indirectness* before scoring (see `cultural-context.md` for reframing techniques).

## Inter-rater calibration

When multiple interviewers score the same candidate, expect drift. Two common patterns:

- **Score compression**: everyone converges toward 3 ("safe" middle). Counter: require interviewers to justify any score above or below 3 with specific evidence.
- **Halo transfer**: one interviewer's strong impression leaks into others through debrief. Counter: require per-competency scores to be written down *before* the group debrief, not adjusted during it.

### Quarterly calibration session protocol

1. Pick a recorded response (e.g. from a past interview you have permission to use) or a fictional one you write together
2. Each interviewer scores it independently, including written justification
3. Compare scores side-by-side before any discussion
4. Discuss the biggest deltas — focus on *why* each interviewer landed where they did
5. Update the team's shared calibration doc with any anchors you agreed on

The goal is not consensus on every answer, but shared understanding of what each anchor means.
