# Anti-Patterns: Common Interview Mistakes

Behavioral interviews fail more often from **execution mistakes** than from bad question design. This reference catalogs the most common failure modes with concrete before/after examples. When coaching an interviewer or reviewing a question bank, check against this list.

Structure: each anti-pattern has a **Symptom**, a **Why it's bad**, a **Bad example**, and a **Fix**.

---

## A. Question-Design Anti-Patterns

### A1. Leading questions
**Symptom**: The question telegraphs the "right" answer.

**Why it's bad**: Candidates mirror what they sense you want. You learn nothing about their actual behavior.

**Bad**: "Tell me about a time you successfully led a team through a difficult project."

**Fix**: "Tell me about a time you led a team through a difficult project." *(Remove "successfully" — let the candidate decide what qualifies as a relevant example, including failures.)*

---

### A2. Hypothetical questions disguised as behavioral
**Symptom**: The question asks what the candidate *would* do, not what they *did* do.

**Why it's bad**: Hypotheticals measure aspirational self-image, not actual behavior. Behavioral interviews are predictive because past behavior correlates with future behavior — hypotheticals break that link.

**Bad**: "What would you do if a teammate kept missing deadlines?"

**Fix**: "Tell me about a time a teammate kept missing deadlines. What did you do?" *(If the candidate says "that's never happened to me," ask about a related situation rather than accepting a hypothetical.)*

---

### A3. Compound / stacked questions
**Symptom**: Two or three questions mashed into one.

**Why it's bad**: Candidates answer the easiest sub-question and drop the others. You can't tell which parts they *couldn't* answer vs. *chose not to*.

**Bad**: "Tell me about a difficult project — what was the biggest challenge, how did you handle conflict on the team, and what was the outcome?"

**Fix**: Ask one question, let the candidate respond, then probe: "What was the biggest challenge?" → wait → "How did conflict play out?" → wait → "What was the outcome?"

---

### A4. Yes/no phrasing
**Symptom**: The question can be answered in one word.

**Why it's bad**: Gives a verbose candidate license to ramble and a terse candidate an easy exit.

**Bad**: "Have you ever disagreed with your manager?"

**Fix**: "Tell me about a time you disagreed with your manager."

---

### A5. Questions the candidate has no reason to have an answer for
**Symptom**: Asking a junior about strategic vision, or an IC about managing underperformance.

**Why it's bad**: Unfair, wastes interview time, penalizes honest "I haven't had that experience" responses.

**Bad** (to a new grad): "Tell me about a time you had to make a controversial technical decision that affected the whole organization."

**Fix**: Calibrate the question to their level. For a new grad: "Tell me about a time you proposed a technical approach that others pushed back on — even in a class project."

---

### A6. "Tell me about your strengths/weaknesses"
**Symptom**: Treating this classic prompt as a behavioral question.

**Why it's bad**: It's self-assessment, not past behavior. Most candidates have rehearsed answers. It rarely reveals anything new.

**Fix**: Replace with behavioral equivalents. For strengths → "Tell me about a project you're most proud of." For weaknesses → "Tell me about feedback you received that was hard to hear and how you responded."

---

## B. Interview Conduct Anti-Patterns

### B1. Not probing
**Symptom**: Accepting the candidate's first answer and moving on.

**Why it's bad**: Candidates give rehearsed surface answers. Probes reveal whether the experience is real.

**Bad flow**:
> Interviewer: "Tell me about a conflict you resolved."  
> Candidate: "I once had a disagreement with a designer about UI priorities, we talked it out, and we found a middle ground."  
> Interviewer: "Great, next question — tell me about..."

**Fix**: At least 2–3 probes per answer.
> Interviewer: "What specifically was the disagreement?"  
> → "What did you initially propose?"  
> → "How did the designer react to your first attempt?"  
> → "What changed your mind?"

---

### B2. Anchoring on first impression
**Symptom**: Deciding hire/no-hire within the first 5 minutes, then using the rest of the interview to confirm that instinct.

**Why it's bad**: First impressions correlate weakly with job performance. You filter every subsequent answer through the anchor.

**Fix**: Write down your impression after each question, not your running verdict. Only compute the overall recommendation *after* the interview ends, using the rubric.

---

### B3. Filling silence
**Symptom**: Jumping in when the candidate pauses.

**Why it's bad**: Thinking pauses often precede the best answers. If you fill silence, you lose that content.

**Fix**: After asking a question, count silently to 5 before intervening. Use "Take your time" instead of re-phrasing.

---

### B4. Asking questions you already know the answer to
**Symptom**: Reading off the question bank without adapting based on earlier responses.

**Why it's bad**: Wastes interview time. Shows you're not listening.

**Fix**: If an earlier answer already revealed strong (or weak) behavior in a competency, skip questions on that competency and spend the saved time probing a critical gap.

---

### B5. Treating the interview as a test, not a conversation
**Symptom**: Stern delivery, no acknowledgment of answers, immediate next question.

**Why it's bad**: Stresses candidates below their baseline, which compresses score distributions. Strong candidates come across as average.

**Fix**: Brief acknowledgment after each answer ("that's a good example", "thanks for the detail"). Ask warm-up questions to calibrate the candidate's normal state before scoring begins.

---

### B6. Taking poor or no notes
**Symptom**: Relying on memory for the report.

**Why it's bad**: You'll mis-remember. The report becomes impressionistic and biased toward the most recent or vivid answers.

**Fix**: Capture *verbatim quotes*, not paraphrases, for the key 2–3 sentences per answer. The `interview-record-template.md` has a "Notable Quotes" field for exactly this.

---

## C. Scoring Anti-Patterns

### C1. Halo effect
**Symptom**: A single strong answer (or trait) elevates scores on unrelated competencies.

**Why it's bad**: Violates the premise of separate competency scoring.

**Fix**: Score each competency independently on the spot, before computing an overall. Ask yourself: "What specific evidence do I have for *this* competency?"

---

### C2. Recency bias
**Symptom**: The last 15 minutes of the interview disproportionately drive the final rating.

**Why it's bad**: The ending isn't more predictive than the middle.

**Fix**: Score per-question immediately after each answer, not at the end of the interview. Aggregate at the end.

---

### C3. Contrast effect (candidate comparison)
**Symptom**: Scoring a candidate higher because the previous candidate was weaker, or vice versa.

**Why it's bad**: The bar should be the *role requirements*, not other candidates.

**Fix**: Score against rubric anchors, not against memory of other candidates. Calibrate with the team quarterly.

---

### C4. Confirmation bias on resume
**Symptom**: Looking for evidence that confirms the resume's story instead of challenging it.

**Why it's bad**: Strong resumes can hide weak actual experience. Weaker resumes can hide strong experience.

**Fix**: Treat the resume as one input. When a candidate mentions a project from their resume, probe *their specific contribution*, not just that the project happened.

---

### C5. Single-answer verdict
**Symptom**: One dramatic failure (or success) collapses the scoring.

**Why it's bad**: Everyone has outlier stories. Patterns predict performance, not single incidents.

**Fix**: Require 2–3 examples for critical competencies before calling a rating. Flag single-point ratings for follow-up.

---

## D. Report Anti-Patterns

### D1. Vague claims without evidence
**Bad**: "Good communication skills. Strong problem-solver."

**Fix**: Each claim must cite a specific question and quote. "Communication (4/5): explained the database replication issue to the VP using customer-impact framing rather than latency metrics — quote: 'I wanted them to feel the risk to customer trust.'"

---

### D2. "Culture fit" as a standalone category
**Symptom**: Rating culture fit separately from observable behavior.

**Why it's bad**: "Culture fit" is the single most abused category for unconscious bias. It's usually a rationalization for how much the interviewer enjoyed the conversation.

**Fix**: Replace with specific *values-based* behaviors. If your company values "customer obsession," ask a customer-obsession question and score based on the answer. Don't score a hallway vibe.

---

### D3. Generic recommendations
**Bad**: "Strong candidate, recommend moving forward."

**Fix**: Tie the recommendation to specific observed evidence and next steps. "Strong Hire based on exceptional problem-solving (memory leak example) and staff-level technical judgment (gRPC vs REST decision). Suggested next: validate system-design depth in the next round and reference-check the 'independent initiative' claim on the on-call rotation rescue."

---

### D4. Negative reports without actionable feedback
**Symptom**: Low-score report with no guidance for the candidate or hiring team.

**Why it's bad**: Wastes learning opportunity for everyone.

**Fix**: For No Hire / Lean No Hire, note one development-focused observation the recruiter can share if the candidate asks for feedback (legal/policy permitting).

---

## Quick checklist for question banks

Before finalizing a question bank, scan for:

- [ ] No leading adjectives ("successfully", "best", "worst")
- [ ] All questions start with "Tell me about a time..." or "Describe..." or "Walk me through..."
- [ ] No "would you" / "what if" phrasing
- [ ] One question per question (no stacking)
- [ ] All questions appropriate to the seniority level
- [ ] Probes are prepared for each question
- [ ] Scoring anchors are concrete, not abstract

## Quick checklist for interview conduct

- [ ] Wrote down per-question impression before moving on
- [ ] Used at least 2 probes on critical questions
- [ ] Captured at least one verbatim quote per answer
- [ ] Did not reveal my verdict via tone or body language
- [ ] Gave the candidate time to ask their questions
- [ ] Computed the overall rating *after* the interview, from per-question scores
