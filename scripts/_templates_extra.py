"""Extra behavioral-interview question templates.

Loaded dynamically by generate-questions.py. Kept separate from the main
QUESTION_TEMPLATES / QUESTION_TEMPLATES_ZH_TW dicts so that:

1. Adding Q2 variants or gap-fill questions does not balloon the main file.
2. The merge is idempotent — running generate-questions.py with this file
   absent still produces a valid (but smaller) question bank.

Structure:
    EXTRA_EN[competency_key] = [ {q, look_for, probes}, ... ]
    EXTRA_ZH[competency_key] = [ {q, look_for, probes}, ... ]

Each entry is appended to the existing list for that competency. Gap-fill
competencies (no entry in the main dict) start from scratch here.
"""


EXTRA_EN: dict[str, list[dict]] = {
    # =========================================================================
    # Universal competencies — Q2 variants
    # =========================================================================
    "conflict-resolution": [
        {
            "q": "Tell me about a time you had a disagreement with a peer or manager that you felt strongly about. How did it play out?",
            "look_for": "Willingness to engage, data or reasoning used to make the case, graceful acceptance or persistence",
            "probes": [
                "What made you confident enough to push back?",
                "How did the other person respond initially?",
                "Looking back, would you raise it the same way?",
            ],
        },
    ],

    # =========================================================================
    # Engineering — Q2 variants
    # =========================================================================
    "technical-decision-making": [
        {
            "q": "Describe a technical decision you made that you later regretted. What would you do differently?",
            "look_for": "Honest reflection, concrete lessons, willingness to name the cost, not just the decision",
            "probes": [
                "When did you realize it was wrong?",
                "How did you communicate the reversal?",
                "What signal do you now watch for that you missed then?",
            ],
        },
    ],
    "system-design": [
        {
            "q": "Walk me through a system you designed where the hardest part wasn't the happy path. What edge cases shaped the design?",
            "look_for": "Failure modes, scale boundaries, explicit non-goals, trade-offs between cost/complexity/speed",
            "probes": [
                "Which constraint ended up binding the design?",
                "What did you intentionally not solve for, and why?",
                "If traffic 10x'd, what breaks first?",
            ],
        },
    ],
    "code-quality": [
        {
            "q": "Tell me about a time you pushed back on a code review or received feedback that changed how you write code. What stuck with you?",
            "look_for": "Openness to feedback, ability to defend choices with reasoning, internalized principles not rules",
            "probes": [
                "Was this a style thing or a substance thing?",
                "How do you now know when a reviewer's taste differs from a real issue?",
                "What do you look for when you review others?",
            ],
        },
    ],
    "debugging": [
        {
            "q": "Tell me about a bug that took days or weeks to find. What made it hard, and how did you finally pin it down?",
            "look_for": "Hypothesis-driven reasoning, reproducibility work, instrumentation, knowing when to step back",
            "probes": [
                "What was your first hypothesis, and why was it wrong?",
                "What tool or technique unlocked it in the end?",
                "What did you add to prevent a repeat?",
            ],
        },
    ],
    "technical-mentorship": [
        {
            "q": "Describe a time you helped a teammate grow past a specific technical weakness. What did you actually do?",
            "look_for": "Specific diagnosis of the gap, concrete coaching steps, patience, celebrating growth not credit",
            "probes": [
                "How did you figure out what was really holding them back?",
                "What did you try that didn't land, and what worked?",
                "How is the relationship today?",
            ],
        },
    ],

    # =========================================================================
    # Product — Q2 variants
    # =========================================================================
    "customer-empathy": [
        {
            "q": "Tell me about a time customer research changed your mind on something you'd been sure about. What did you hear that shifted you?",
            "look_for": "Willingness to be wrong, attention to the user's actual words, structural change in thinking",
            "probes": [
                "What were you sure of going in?",
                "What specifically did the users say or do that changed it?",
                "How did you test that the new belief was right?",
            ],
        },
    ],
    "prioritization": [
        {
            "q": "Describe a quarter or release where you had to cut something important. How did you pick what to cut and how did you communicate it?",
            "look_for": "Explicit criteria, opportunity-cost thinking, stakeholder management, owning the hard call",
            "probes": [
                "Who pushed back hardest, and how did you handle it?",
                "What did you wish you could have kept?",
                "Did the cut prove right over time?",
            ],
        },
    ],
    "strategic-thinking": [
        {
            "q": "Tell me about a time you argued for a direction that the rest of the team or company didn't initially see. How did you build the case?",
            "look_for": "Clear thesis, structured argument, grasp of market/user/competitive dynamics, willingness to be contrarian",
            "probes": [
                "What made you confident enough to push?",
                "What was the counter-argument you had to beat?",
                "Looking back, was the bet right for the reasons you thought?",
            ],
        },
    ],
    "stakeholder-management": [
        {
            "q": "Describe a project where one stakeholder was a blocker or skeptic. How did you get them on board?",
            "look_for": "Understanding their real concern, reframing, trading, patient relationship-building",
            "probes": [
                "What did you learn about what they actually cared about?",
                "What did you offer them that changed the calculus?",
                "How did the relationship evolve after the project?",
            ],
        },
    ],
    "data-driven": [
        {
            "q": "Tell me about a decision where the data pointed one way but your instinct pointed another. What did you do?",
            "look_for": "Respect for data without worshipping it, awareness of metrics' limits, clear reasoning for override (if any)",
            "probes": [
                "What was your instinct based on?",
                "How did you decide which signal to weight?",
                "Who did you ask for a sanity check?",
            ],
        },
    ],

    # =========================================================================
    # Design — Q2 variants
    # =========================================================================
    "design-thinking": [
        {
            "q": "Tell me about a design challenge where your first instinct turned out to be wrong. What changed your view?",
            "look_for": "Divergence before convergence, willingness to throw work away, user-centric reframing",
            "probes": [
                "What made you rethink?",
                "How many iterations did it take?",
                "Looking back, what would have shortened the loop?",
            ],
        },
    ],
    "user-research": [
        {
            "q": "Describe a research study you ran that produced a surprising or inconvenient finding. How did you act on it?",
            "look_for": "Methodological rigor, honest reporting, courage to share disappointing results",
            "probes": [
                "What was the hypothesis going in?",
                "How did you convince the team to take it seriously?",
                "What did you change as a result?",
            ],
        },
    ],
    "visual-communication": [
        {
            "q": "Tell me about a time a stakeholder rejected your design. How did you defend or iterate?",
            "look_for": "Distinguishing taste from feedback, re-presenting without defensiveness, substance over polish",
            "probes": [
                "What was the real objection underneath the words?",
                "How did you restructure your argument?",
                "What did you learn about presenting to that audience?",
            ],
        },
    ],

    # =========================================================================
    # Leadership — Q2 variants
    # =========================================================================
    "team-building": [
        {
            "q": "Describe a hiring decision you made that you now think was wrong — either hiring or passing. What did you miss?",
            "look_for": "Self-critical reflection, pattern recognition, change in approach as a result",
            "probes": [
                "What signal was there that you dismissed?",
                "How did you handle the consequences?",
                "What do you now weight differently in interviews?",
            ],
        },
    ],
    "strategic-vision": [
        {
            "q": "Tell me about a long-term bet you made that most of your team or leadership didn't believe in at first. How did you build conviction and alignment?",
            "look_for": "Narrative clarity, evidence-gathering, patience, willingness to be accountable for the bet",
            "probes": [
                "What was the strongest objection?",
                "How did you decide it was worth persisting vs. pivoting?",
                "Did it pay off?",
            ],
        },
    ],
    "performance-management": [
        {
            "q": "Tell me about a time you had to give difficult feedback to a strong performer. How did you do it?",
            "look_for": "Directness without harshness, specific evidence, partnership mindset, follow-through",
            "probes": [
                "How did you prepare?",
                "What was their reaction, and how did you hold the line?",
                "Did the behavior change?",
            ],
        },
    ],
    "change-management": [
        {
            "q": "Describe an organizational change you led that had significant resistance. How did you move it forward?",
            "look_for": "Understanding the source of resistance, sequencing the change, visible quick wins, psychological safety",
            "probes": [
                "Who was the loudest resistor and why?",
                "What symbolic move signaled the shift?",
                "What's still incomplete, and why?",
            ],
        },
    ],

    # =========================================================================
    # Sales — Q2 variants
    # =========================================================================
    "relationship-building": [
        {
            "q": "Tell me about a client relationship that took a long time to earn. What made the difference?",
            "look_for": "Patience, consistent follow-through, giving before asking, reading the relationship honestly",
            "probes": [
                "What was their initial resistance?",
                "What did you do that others wouldn't have?",
                "How does the relationship look today?",
            ],
        },
    ],
    "negotiation": [
        {
            "q": "Describe a negotiation where you had to walk away from something you wanted to protect a bigger outcome. What was the trade?",
            "look_for": "Clear hierarchy of goals, willingness to concede, long-term thinking over short-term wins",
            "probes": [
                "What made you clear on which lever to pull?",
                "How did the other side react?",
                "Looking back, did you give up too much or too little?",
            ],
        },
    ],

    # =========================================================================
    # Operations — Q2 variants
    # =========================================================================
    "process-optimization": [
        {
            "q": "Tell me about a process you tried to improve that resisted change. What did you learn about why?",
            "look_for": "Respect for Chesterton's fence, diagnosis of cultural vs. structural blockers, course correction",
            "probes": [
                "What did you initially miss about why the process existed?",
                "How did you reframe your approach?",
                "Did you eventually change it, and how?",
            ],
        },
    ],
    "cross-functional-coordination": [
        {
            "q": "Describe a cross-team initiative that stalled. How did you restart it?",
            "look_for": "Diagnosing the real blockage (not the stated one), reconvening, re-scoping when needed",
            "probes": [
                "What was the stated reason for the stall, and what was the real reason?",
                "Who did you need to re-engage first?",
                "What did you do differently the second time?",
            ],
        },
    ],
    "risk-management": [
        {
            "q": "Tell me about a time a risk you had flagged became real. How did your prior work help — or not?",
            "look_for": "Honesty about limits of prior mitigation, calm response under pressure, learning loop",
            "probes": [
                "Was the impact bigger or smaller than you'd projected?",
                "What part of your mitigation plan actually worked?",
                "What do you watch for now that you didn't then?",
            ],
        },
    ],
    "execution-rigor": [
        {
            "q": "Describe a project where you had to absorb a late change and still hit the date. What had to give?",
            "look_for": "Re-planning, transparent trade-offs, not heroics as a first resort",
            "probes": [
                "What did you cut or defer?",
                "How did you communicate the change to the team?",
                "What would you have wanted earlier to avoid the scramble?",
            ],
        },
    ],

    # =========================================================================
    # Marketing — Q2 variants
    # =========================================================================
    "creative-strategy": [
        {
            "q": "Tell me about a creative idea you championed that the data couldn't fully justify upfront. How did you argue for it?",
            "look_for": "Clear hypothesis, bounded experiment, storytelling grounded in insight, willingness to measure",
            "probes": [
                "What was the strongest objection?",
                "How did you scope the bet to limit downside?",
                "How did it turn out, and what would you change?",
            ],
        },
    ],
    "analytical-thinking": [
        {
            "q": "Describe a time you changed a campaign mid-flight based on data. What did the numbers show, and what did you do?",
            "look_for": "Fast read of signal, separating statistical noise, decisive action, clean post-mortem",
            "probes": [
                "How long did you give it before acting?",
                "What did you cut vs. double down on?",
                "What did you learn about your targeting or creative?",
            ],
        },
    ],

    # =========================================================================
    # Finance — Q2 variants
    # =========================================================================
    "accuracy-under-pressure": [
        {
            "q": "Tell me about a time you caught an error — yours or someone else's — late in a reporting cycle. How did you handle it?",
            "look_for": "Transparency, controlled response (not panic), clear escalation, post-mortem",
            "probes": [
                "How did you decide who needed to know and when?",
                "What was the root cause?",
                "What control did you add to prevent recurrence?",
            ],
        },
    ],
    "financial-judgment": [
        {
            "q": "Describe a time the numbers looked fine but something felt off. What did you check, and what did you find?",
            "look_for": "Pattern recognition, willingness to dig without a clear lead, structured anomaly investigation",
            "probes": [
                "What triggered the gut feeling?",
                "What was the first thing you pulled to check?",
                "How did you communicate the finding?",
            ],
        },
    ],
    "business-partnership": [
        {
            "q": "Tell me about a time you had to push back on a business partner's plan from a finance perspective. How did you preserve the relationship?",
            "look_for": "Framing the pushback as help, offering alternatives, speaking the business's language",
            "probes": [
                "What was their initial reaction?",
                "How did you translate the finance concern into their terms?",
                "What did the relationship look like six months later?",
            ],
        },
    ],

    # =========================================================================
    # HR / People — Q2 variants
    # =========================================================================
    "empathy-and-discretion": [
        {
            "q": "Tell me about a highly sensitive employee situation you handled. What did you hold privately, and what did you escalate?",
            "look_for": "Judgment about the line between discretion and duty, care for the person, protecting the org",
            "probes": [
                "How did you decide what to share with whom?",
                "What would you do differently?",
                "How do you handle it when discretion and disclosure obligations collide?",
            ],
        },
    ],
    "candidate-or-employee-advocacy": [
        {
            "q": "Describe a time you pushed back on a hiring manager or leader on behalf of a candidate or employee. What happened?",
            "look_for": "Willingness to advocate up, staying evidence-based, holding a position gracefully",
            "probes": [
                "What was the core disagreement?",
                "How did you argue the case?",
                "How did it resolve?",
            ],
        },
    ],
    "stakeholder-influence": [
        {
            "q": "Tell me about a time you had to change a leader's mind on a people decision. What did that look like?",
            "look_for": "Respectful persuasion, evidence over emotion, patience, relationship preservation",
            "probes": [
                "What was their initial position?",
                "What data or story moved them?",
                "Would you do it the same way again?",
            ],
        },
    ],

    # =========================================================================
    # Customer Success — Q2 variants
    # =========================================================================
    "customer-advocacy": [
        {
            "q": "Tell me about a time you pushed product or engineering hard for a customer fix. How did you make the case?",
            "look_for": "Clear articulation of customer impact, knowing the internal audience, trading for priority",
            "probes": [
                "How did you quantify or qualify the pain?",
                "What was the counter-argument?",
                "How did the fix land for the customer?",
            ],
        },
    ],
    "de-escalation": [
        {
            "q": "Describe a time an angry customer became a happy one because of how you handled the situation. What did you do in the first five minutes?",
            "look_for": "Listening before fixing, owning without over-promising, concrete follow-through",
            "probes": [
                "What did they actually need (vs. what they asked for)?",
                "What did you do in the first hour, day, week?",
                "Are they still a customer?",
            ],
        },
    ],
    "retention-mindset": [
        {
            "q": "Tell me about a customer at risk of churning that you saved. What signals did you pick up, and what did you do?",
            "look_for": "Early-warning awareness, proactive intervention, addressing root cause not symptom",
            "probes": [
                "When did you first see the risk?",
                "What was the root cause of the churn risk?",
                "What was the longer-term fix?",
            ],
        },
    ],

    # =========================================================================
    # Research — Q2 variants
    # =========================================================================
    "scientific-rigor": [
        {
            "q": "Describe a time peer review or replication pushed you to change a conclusion. What did the process surface?",
            "look_for": "Openness to critique, distinguishing methodological issues from presentation issues, intellectual honesty",
            "probes": [
                "What specifically did reviewers catch?",
                "What did you change in your next study as a result?",
                "How do you pre-empt that kind of issue now?",
            ],
        },
    ],
    "research-communication": [
        {
            "q": "Tell me about a time you had to explain your work to an audience that didn't share your field's vocabulary. How did you bridge?",
            "look_for": "Analogies, respecting the audience's intelligence, separating jargon from substance",
            "probes": [
                "What did you strip out, and what did you keep?",
                "How did you know they understood?",
                "What do you reach for when someone glazes over?",
            ],
        },
    ],
    "long-horizon-thinking": [
        {
            "q": "Describe a line of research you pursued for years despite slow visible progress. How did you stay grounded and productive?",
            "look_for": "Clear research question, intermediate milestones, honest self-check loops, resilience without delusion",
            "probes": [
                "How did you distinguish persistence from stubbornness?",
                "What kept you going?",
                "What signal would have told you to stop?",
            ],
        },
    ],

    # =========================================================================
    # Legal — Q2 variants
    # =========================================================================
    "legal-reasoning": [
        {
            "q": "Tell me about a time you had to build a legal position on a question with sparse or ambiguous precedent. How did you approach it?",
            "look_for": "Structured analogy from related cases, honest weighing of strength, laying out alternatives",
            "probes": [
                "What was the strongest counter-position?",
                "How did you communicate uncertainty to the client?",
                "How did it hold up?",
            ],
        },
    ],
    "risk-assessment": [
        {
            "q": "Describe a business request where the legal answer was 'it depends.' How did you help the business decide?",
            "look_for": "Translating risk into business terms, structured options with trade-offs, not hiding behind 'no'",
            "probes": [
                "How did you frame the risk for a non-lawyer?",
                "What mitigations did you propose?",
                "What did they choose, and what did you learn?",
            ],
        },
    ],
    "client-counseling": [
        {
            "q": "Tell me about a time a client wanted to do something legally risky that they were emotionally committed to. How did you counsel them?",
            "look_for": "Active listening, reframing, preserving relationship while holding the line, documenting",
            "probes": [
                "What was their real motivation?",
                "How did you redirect without shutting down?",
                "What did you document?",
            ],
        },
    ],

    # =========================================================================
    # Healthcare — Q2 variants
    # =========================================================================
    "patient-safety": [
        {
            "q": "Tell me about a time you escalated a safety concern up the chain when you knew it would be uncomfortable. What was the outcome?",
            "look_for": "Courage, clear documentation, following protocol, prioritizing patient over hierarchy",
            "probes": [
                "What made you confident it was worth escalating?",
                "How did you handle the response?",
                "What did the system learn?",
            ],
        },
    ],
    "clinical-judgment": [
        {
            "q": "Describe a case where the textbook answer didn't fit the patient in front of you. What did you do?",
            "look_for": "Knowing when to trust protocol vs. pattern recognition, consulting, humility",
            "probes": [
                "What didn't match?",
                "Who did you consult, and how fast?",
                "What was the outcome?",
            ],
        },
    ],
    "empathy-under-pressure": [
        {
            "q": "Tell me about a time you had to deliver difficult news to a patient or family while managing your own stress. How did you ground yourself?",
            "look_for": "Self-awareness, pacing the conversation, concrete next steps offered, follow-through",
            "probes": [
                "What did you do before walking in?",
                "How did you read the room?",
                "What did you leave them with?",
            ],
        },
    ],

    # =========================================================================
    # Gap fills — competencies that previously had no template (Q1)
    # =========================================================================
    "design-systems": [
        {
            "q": "Tell me about a design system you built or significantly contributed to. What trade-offs did you wrestle with between flexibility and consistency?",
            "look_for": "Systems thinking, contribution model, adoption strategy, versioning, accessibility baked in",
            "probes": [
                "How did you get other designers or engineers to adopt it?",
                "Where did you intentionally leave flexibility, and why?",
                "What's the thing you'd redesign if you started over?",
            ],
        },
    ],
    "iteration": [
        {
            "q": "Describe a design you shipped in version 1, then revised meaningfully in v2 based on feedback. What did you change and why?",
            "look_for": "Openness to feedback loops, ability to detach from initial idea, evidence-driven iteration",
            "probes": [
                "What signal triggered the revision?",
                "What did you preserve, and what did you throw away?",
                "How did you decide you were done iterating?",
            ],
        },
    ],
    "audience-understanding": [
        {
            "q": "Tell me about a time you dramatically refined your audience segmentation and it changed the outcome of a campaign or product. What did you learn?",
            "look_for": "Research-based segmentation (not demographic shortcuts), specific pivots, clear causal read",
            "probes": [
                "What was the segmentation you started with?",
                "What data or conversation changed it?",
                "How did you test that the new segments were real?",
            ],
        },
    ],
    "cross-channel-execution": [
        {
            "q": "Describe a multi-channel campaign you owned. How did you keep the message coherent while adapting to each channel's strengths?",
            "look_for": "Channel-aware adaptation, not just copy-paste, consistent narrative core, measurement across channels",
            "probes": [
                "Which channel needed the biggest adaptation and why?",
                "How did you measure attribution across channels?",
                "What would you do differently?",
            ],
        },
    ],
    "brand-stewardship": [
        {
            "q": "Tell me about a time someone proposed a tactic that would have driven short-term results but hurt the brand. How did you handle it?",
            "look_for": "Clear articulation of brand value as long-term asset, ability to offer alternatives, holding the line",
            "probes": [
                "What was the shortcut, and why was it tempting?",
                "How did you make the long-term cost real to stakeholders?",
                "What did you propose instead?",
            ],
        },
    ],
    "pipeline-management": [
        {
            "q": "Tell me about a quarter where your pipeline forecast was significantly off. What did you learn about your process?",
            "look_for": "Honesty about the miss, structural changes to forecasting, discipline about stage definitions",
            "probes": [
                "Was it volume, velocity, or conversion that missed?",
                "What was the forecasting assumption that broke?",
                "What's different in how you forecast now?",
            ],
        },
    ],
    "objection-handling": [
        {
            "q": "Describe a deal where the customer's objection was the real one — not the surface one. How did you get underneath it?",
            "look_for": "Active listening, reframing, patience, evidence-based counter-argument",
            "probes": [
                "How did you know the stated objection wasn't the real one?",
                "What did they actually care about?",
                "Did you close the deal?",
            ],
        },
    ],
    "customer-success": [
        {
            "q": "Tell me about a customer whose long-term success required short-term revenue trade-offs. How did you make the case internally?",
            "look_for": "Lifetime-value thinking, willingness to push against quarterly pressure, clear customer-first reasoning",
            "probes": [
                "What was the short-term cost?",
                "How did you get sign-off?",
                "Did the long-term bet pay off?",
            ],
        },
    ],
    "systems-thinking": [
        {
            "q": "Describe a time a fix in one part of the operation caused a problem elsewhere. How did you diagnose and resolve it?",
            "look_for": "Awareness of second-order effects, feedback loops, willingness to look beyond the local cause",
            "probes": [
                "What signal first told you the fix had a side effect?",
                "How did you map the cascade?",
                "What did you add to your process to catch this earlier next time?",
            ],
        },
    ],
    "compliance-mindset": [
        {
            "q": "Tell me about a time you had to say no to a business request because of a control or policy, while still helping them achieve the goal. How did you handle it?",
            "look_for": "Knowing the intent of controls (not just the letter), offering alternatives, holding firmly without antagonism",
            "probes": [
                "How did you explain why the control existed?",
                "What alternative did you propose?",
                "How did the relationship come out?",
            ],
        },
    ],
    "analytical-rigor": [
        {
            "q": "Describe an analysis you did where the initial result would have been misleading if you'd stopped there. What made you dig deeper?",
            "look_for": "Skepticism about first results, awareness of confounds, structured robustness checks",
            "probes": [
                "What was the first result, and why was it misleading?",
                "What did the deeper analysis show?",
                "How do you now guard against shipping a premature finding?",
            ],
        },
    ],
    "process-design": [
        {
            "q": "Tell me about an HR process you designed or redesigned. How did you balance scalability with avoiding bureaucracy?",
            "look_for": "Human-centered design, clear ownership, lightweight defaults, measurable outcomes",
            "probes": [
                "What did you remove or simplify from the prior version?",
                "How did you test the process before rolling it out?",
                "How do you know it's still working?",
            ],
        },
    ],
    "data-informed-people-decisions": [
        {
            "q": "Describe a people decision where data and intuition pointed in different directions. How did you weigh them?",
            "look_for": "Respect for both signals, awareness of what metrics miss, accountability for the call",
            "probes": [
                "What was the data saying?",
                "What was the intuition based on?",
                "Looking back, which was closer to right?",
            ],
        },
    ],
    "proactive-outreach": [
        {
            "q": "Tell me about a time you reached out to a customer before they reached out to you. What triggered the outreach, and what happened?",
            "look_for": "Clear signal interpretation, well-timed intervention, not performative check-ins",
            "probes": [
                "What signal told you it was time?",
                "How did you open the conversation?",
                "What did the customer say they appreciated?",
            ],
        },
    ],
    "cross-team-translation": [
        {
            "q": "Describe a situation where you had to translate a customer's frustration into something engineering or product could act on. How did you bridge the two?",
            "look_for": "Empathy for both sides, reframing without losing signal, productive handoff",
            "probes": [
                "What was lost in translation if you hadn't bridged it?",
                "What language shift did you use for each side?",
                "Did it land?",
            ],
        },
    ],
    "interdisciplinary-collaboration": [
        {
            "q": "Tell me about a research project where a collaborator from another field pushed back on your methodology. How did you engage?",
            "look_for": "Curiosity over defensiveness, learning the other field's norms, productive synthesis",
            "probes": [
                "What was the core methodological difference?",
                "What did you learn from their perspective?",
                "How did the final work reflect both disciplines?",
            ],
        },
    ],
    "experimental-design": [
        {
            "q": "Describe a study where you had to choose between the ideal design and what was feasible given constraints. What did you compromise, and what did you protect?",
            "look_for": "Rigor about what's load-bearing in a design, explicit limits on claims, creative within constraints",
            "probes": [
                "What constraint was binding?",
                "What analysis did you add to check the compromise didn't break the inference?",
                "What would you do with more resources?",
            ],
        },
    ],
    "regulatory-navigation": [
        {
            "q": "Tell me about a time a new regulation or interpretation affected a business you supported. How did you help them adapt?",
            "look_for": "Staying current, pragmatic translation, clear timeline, ownership of implementation",
            "probes": [
                "How did you first hear about the change?",
                "What was the hardest part of the adaptation?",
                "How did you ensure it stuck?",
            ],
        },
    ],
    "ethical-judgment": [
        {
            "q": "Describe a situation where your professional or ethical obligations created tension with what a client or colleague wanted. How did you handle it?",
            "look_for": "Clear grasp of the obligation, courage to name it, care for the relationship, documentation",
            "probes": [
                "What was the specific obligation in play?",
                "How did you raise it?",
                "How did it resolve?",
            ],
        },
    ],
    "interdisciplinary-teamwork": [
        {
            "q": "Tell me about a time you coordinated with other clinicians — doctors, specialists, pharmacists — to care for a complex patient. How did you make it work?",
            "look_for": "Clear handoff, respectful communication across roles, patient-centered focus, closing loops",
            "probes": [
                "Where did coordination almost break down?",
                "How did you handle a disagreement between two clinicians?",
                "What would you improve about the handoff?",
            ],
        },
    ],
    "compliance-and-documentation": [
        {
            "q": "Tell me about a time your documentation caught a problem — or, conversely, a time incomplete documentation caused one. What did you learn?",
            "look_for": "Respect for documentation as care, not just bureaucracy, attention to detail, systemic improvement",
            "probes": [
                "What was the specific gap or catch?",
                "How did you raise it without blame?",
                "What process changed as a result?",
            ],
        },
    ],
    "organizational-design": [
        {
            "q": "Describe a time you changed team structure — reorg, splitting, merging — to improve outcomes. How did you decide, and what happened?",
            "look_for": "Clear diagnosis of the root problem, willingness to endure short-term pain, communication of rationale, measuring outcome",
            "probes": [
                "What alternative did you consider and rule out?",
                "How did you handle the people impact?",
                "Did the change achieve what you hoped?",
            ],
        },
    ],
}


EXTRA_ZH: dict[str, list[dict]] = {
    # =========================================================================
    # 通用職能 — Q2 變體
    # =========================================================================
    "conflict-resolution": [
        {
            "q": "請分享一次你對某個議題感到很有把握、因此與同事或主管有過意見分歧的經驗。整件事如何發展?",
            "look_for": "願意正面面對、用數據或理由建立論點、能優雅接受或堅持到底",
            "probes": [
                "是什麼讓你有信心提出異議?",
                "對方一開始的反應是什麼?",
                "回頭看,你會用同樣的方式提出嗎?",
            ],
        },
    ],

    # =========================================================================
    # Engineering — Q2 變體
    # =========================================================================
    "technical-decision-making": [
        {
            "q": "描述一個你後來覺得後悔的技術決策。如果重來你會怎麼做?",
            "look_for": "誠實的反省、具體的教訓、願意說明代價而非只陳述決定",
            "probes": [
                "你是什麼時候發現這個決策錯了?",
                "你如何向團隊溝通這個逆轉?",
                "現在你會注意哪個當時忽略的訊號?",
            ],
        },
    ],
    "system-design": [
        {
            "q": "請帶我走過一個你設計的系統,其中最困難的部分不是 happy path。哪些邊界情況形塑了這個設計?",
            "look_for": "失效模式、規模邊界、明確的 non-goals、成本/複雜度/速度的取捨",
            "probes": [
                "最後哪個限制條件是卡住設計的關鍵?",
                "你刻意不處理哪些問題?為什麼?",
                "如果流量突然變 10 倍,哪裡會先壞?",
            ],
        },
    ],
    "code-quality": [
        {
            "q": "請分享一次你在 code review 中推回意見、或接受某個回饋後改變了你寫 code 的方式的經驗。哪句話讓你記到現在?",
            "look_for": "對回饋的開放性、能用理由為自己的選擇辯護、內化原則而非死記規則",
            "probes": [
                "這是風格問題還是本質問題?",
                "你現在怎麼區分 reviewer 的偏好與真正的問題?",
                "當你在 review 別人時,你看的是什麼?",
            ],
        },
    ],
    "debugging": [
        {
            "q": "請分享一個你花了好幾天甚至好幾週才找到的 bug。它為什麼難?你最後是怎麼破案的?",
            "look_for": "以假設驅動的推論、可重現性處理、儀器化、懂得適時退一步",
            "probes": [
                "你的第一個假設是什麼?為什麼是錯的?",
                "最後是哪個工具或技巧讓你破解的?",
                "你加入了什麼機制來防止它再發生?",
            ],
        },
    ],
    "technical-mentorship": [
        {
            "q": "描述一次你幫助一位同事克服某個特定技術弱點的經驗。你實際做了什麼?",
            "look_for": "具體診斷問題所在、具體輔導步驟、耐心、為對方的成長喝采而非搶功勞",
            "probes": [
                "你怎麼看出對方真正卡住的地方?",
                "什麼做法沒奏效?什麼做法有效?",
                "你們現在的關係如何?",
            ],
        },
    ],

    # =========================================================================
    # Product — Q2 變體
    # =========================================================================
    "customer-empathy": [
        {
            "q": "請分享一次 user research 讓你改變原本很有把握想法的經驗。你聽到什麼讓你動搖了?",
            "look_for": "願意承認自己錯、對使用者實際說的話保持專注、思考結構上的改變",
            "probes": [
                "你原本有把握的是什麼?",
                "使用者具體說了什麼或做了什麼讓你改變想法?",
                "你如何驗證新的想法是對的?",
            ],
        },
    ],
    "prioritization": [
        {
            "q": "描述一個你不得不砍掉重要項目的季度或 release。你如何選擇要砍什麼?如何溝通?",
            "look_for": "明確的判斷標準、機會成本思維、利害關係人管理、承擔艱難決策",
            "probes": [
                "誰反對最激烈?你如何處理?",
                "有什麼你希望可以保留的?",
                "事後來看,這個砍法是對的嗎?",
            ],
        },
    ],
    "strategic-thinking": [
        {
            "q": "請分享一次你主張一個團隊或公司原本不認同的方向的經驗。你如何建立論點?",
            "look_for": "清楚的論點、有結構的論證、對市場/使用者/競爭動態的掌握、敢於逆勢而行",
            "probes": [
                "什麼讓你有信心推動?",
                "你必須擊敗最強的反對論點是什麼?",
                "事後看,這個賭注的理由是不是對的?",
            ],
        },
    ],
    "stakeholder-management": [
        {
            "q": "描述一個有某位關鍵 stakeholder 一直擋你或質疑你的專案。你如何爭取到他們支持?",
            "look_for": "理解對方真正在意的點、重新框架、做交換、有耐心地建立關係",
            "probes": [
                "你學到他們真正在乎的是什麼?",
                "你提供了什麼讓局面翻轉的東西?",
                "專案結束後你們的關係如何演變?",
            ],
        },
    ],
    "data-driven": [
        {
            "q": "請分享一次數據指向一個方向、但你的直覺指向另一個方向的決策。你怎麼做?",
            "look_for": "尊重數據但不盲信、意識到指標的極限、若有 override 也要有清楚的理由",
            "probes": [
                "你的直覺是基於什麼?",
                "你如何決定哪個訊號更重要?",
                "你找誰做 sanity check?",
            ],
        },
    ],

    # =========================================================================
    # Design — Q2 變體
    # =========================================================================
    "design-thinking": [
        {
            "q": "請分享一個你第一直覺是錯的設計挑戰。什麼讓你改變想法?",
            "look_for": "先發散再收斂、願意捨棄自己的作品、以使用者為中心重新框架",
            "probes": [
                "什麼讓你重新思考?",
                "這花了你幾輪迭代?",
                "事後看,什麼能縮短這個循環?",
            ],
        },
    ],
    "user-research": [
        {
            "q": "描述一個你做過的研究,結果讓人意外或不方便。你如何行動?",
            "look_for": "方法嚴謹、誠實呈報、敢於分享不討喜的結果",
            "probes": [
                "你一開始的假設是什麼?",
                "你如何讓團隊認真看待這個結果?",
                "你因此改變了什麼?",
            ],
        },
    ],
    "visual-communication": [
        {
            "q": "請分享一次 stakeholder 否決你設計的經驗。你如何辯護或迭代?",
            "look_for": "區分品味與實質回饋、不防禦性地重新呈現、內容勝於外觀",
            "probes": [
                "對方話底下真正的反對是什麼?",
                "你如何重新組織論點?",
                "你學到哪些對這個對象的呈現方式?",
            ],
        },
    ],

    # =========================================================================
    # Leadership — Q2 變體
    # =========================================================================
    "team-building": [
        {
            "q": "描述一個你現在認為錯誤的招募決定 — 不論是錄取還是拒絕。你當時漏看了什麼?",
            "look_for": "自我批判的反省、模式識別、因此改變做法",
            "probes": [
                "當時有什麼訊號你沒重視?",
                "你如何承擔後續的後果?",
                "現在你在面試中會看什麼不同的東西?",
            ],
        },
    ],
    "strategic-vision": [
        {
            "q": "請分享一個你推動的長期賭注,但團隊或領導層一開始並不認同。你如何建立信念與共識?",
            "look_for": "清楚的敘事、證據蒐集、耐心、願意為賭注負責",
            "probes": [
                "最強的反對是什麼?",
                "你如何決定要堅持還是轉向?",
                "最後有成功嗎?",
            ],
        },
    ],
    "performance-management": [
        {
            "q": "請分享一次你對一位表現優秀的團隊成員給出困難回饋的經驗。你是怎麼做的?",
            "look_for": "直接但不刻薄、具體證據、夥伴心態、後續追蹤",
            "probes": [
                "你如何準備這次對話?",
                "對方的反應是什麼?你如何堅守立場?",
                "後來行為有改變嗎?",
            ],
        },
    ],
    "change-management": [
        {
            "q": "描述一次你主導的組織變革,而且遭遇明顯阻力。你如何推動前進?",
            "look_for": "理解阻力的來源、有序推動變革、看得見的小勝利、心理安全感",
            "probes": [
                "誰是聲音最大的反對者?為什麼?",
                "什麼象徵性的動作訊號代表了轉變?",
                "還有什麼還沒完成?為什麼?",
            ],
        },
    ],

    # =========================================================================
    # Sales — Q2 變體
    # =========================================================================
    "relationship-building": [
        {
            "q": "請分享一個你花了很長時間才建立起來的客戶關係。什麼是關鍵?",
            "look_for": "耐心、持續兌現承諾、先給予再要求、誠實面對關係",
            "probes": [
                "對方一開始為什麼抗拒?",
                "你做了什麼別人不會做的事?",
                "這個關係現在看起來如何?",
            ],
        },
    ],
    "negotiation": [
        {
            "q": "描述一場談判,你為了保護更大的結果,必須放棄你原本想爭取的東西。那個取捨是什麼?",
            "look_for": "清楚的目標層級、願意讓步、長遠思考而非短期勝利",
            "probes": [
                "你如何確定要放掉哪一邊?",
                "對方如何回應?",
                "事後看,你是讓太多還是讓太少?",
            ],
        },
    ],

    # =========================================================================
    # Operations — Q2 變體
    # =========================================================================
    "process-optimization": [
        {
            "q": "請分享一個你試著改善、卻遭遇阻力的流程。你從中學到什麼?",
            "look_for": "尊重 Chesterton's fence、能診斷阻力是文化還是結構、知所修正",
            "probes": [
                "你一開始漏看了這個流程為什麼存在?",
                "你如何重新調整做法?",
                "最後你改變它了嗎?怎麼改的?",
            ],
        },
    ],
    "cross-functional-coordination": [
        {
            "q": "描述一個跨團隊專案卡住了。你如何讓它重新啟動?",
            "look_for": "診斷真正的卡點(而非表面原因)、重新召集、必要時重新定義範圍",
            "probes": [
                "表面原因是什麼?真正原因是什麼?",
                "你最需要先重新拉回誰?",
                "第二次你做了什麼不同的事?",
            ],
        },
    ],
    "risk-management": [
        {
            "q": "請分享一次你事先標示過的風險最終真的發生了。你先前的準備幫到你了嗎?",
            "look_for": "誠實面對緩解的限制、在壓力下保持冷靜、學習回饋",
            "probes": [
                "影響比你預估的大還是小?",
                "你的緩解計畫哪一部分真的奏效?",
                "現在你會關注哪些當時沒看的訊號?",
            ],
        },
    ],
    "execution-rigor": [
        {
            "q": "描述一個你在接近交期時必須吸收重大變動、仍準時交付的專案。什麼必須被犧牲?",
            "look_for": "重新規劃、透明的取捨、不把英雄主義當作首選",
            "probes": [
                "你砍掉或延後了什麼?",
                "你如何向團隊溝通這個變動?",
                "事前你會希望先拿到什麼資訊來避免這個慌亂?",
            ],
        },
    ],

    # =========================================================================
    # Marketing — Q2 變體
    # =========================================================================
    "creative-strategy": [
        {
            "q": "請分享一個你推動的創意點子,當時數據沒辦法完全支持。你如何爭取?",
            "look_for": "清楚的假設、有限的實驗設計、以洞察為基礎的敘事、願意衡量成果",
            "probes": [
                "最強的反對是什麼?",
                "你如何界定這個賭注的規模以限制風險?",
                "最後結果如何?你會改變什麼?",
            ],
        },
    ],
    "analytical-thinking": [
        {
            "q": "描述一次你根據數據在活動進行中途調整策略的經驗。數據顯示了什麼?你做了什麼?",
            "look_for": "快速解讀訊號、分辨統計雜訊、果斷行動、乾淨的事後檢討",
            "probes": [
                "你給了多少時間才行動?",
                "你砍掉什麼?加碼什麼?",
                "你對 targeting 或創意學到什麼?",
            ],
        },
    ],

    # =========================================================================
    # Finance — Q2 變體
    # =========================================================================
    "accuracy-under-pressure": [
        {
            "q": "請分享一次你在報表週期的後期發現錯誤的經驗 — 不管是你的還是別人的。你如何處理?",
            "look_for": "透明、控制住反應(不慌)、清楚的升級、事後檢討",
            "probes": [
                "你如何決定要讓誰知道、什麼時候讓他們知道?",
                "根本原因是什麼?",
                "你加入了什麼控制機制防止再次發生?",
            ],
        },
    ],
    "financial-judgment": [
        {
            "q": "描述一次數字看起來都對、但你覺得哪裡不對勁的經驗。你去查了什麼?發現什麼?",
            "look_for": "模式識別、沒有明顯線索也願意深入挖、結構化的異常調查",
            "probes": [
                "是什麼觸發你的直覺?",
                "你第一件事是查什麼?",
                "你如何溝通這個發現?",
            ],
        },
    ],
    "business-partnership": [
        {
            "q": "請分享一次你從財務角度必須推回業務夥伴計畫的經驗。你如何保有這個關係?",
            "look_for": "把反對框架成幫忙、提供替代方案、說商業的語言",
            "probes": [
                "對方一開始的反應是什麼?",
                "你如何把財務的疑慮翻譯成他們的語言?",
                "六個月後你們的關係如何?",
            ],
        },
    ],

    # =========================================================================
    # HR / People — Q2 變體
    # =========================================================================
    "empathy-and-discretion": [
        {
            "q": "請分享一次你處理過的高敏感度員工情境。你選擇自己承接哪些、升級哪些?",
            "look_for": "能判斷保密與責任的界線、對當事人有同理、保護組織",
            "probes": [
                "你如何決定把什麼內容分享給誰?",
                "你會改變什麼做法?",
                "當保密義務與告知義務衝突時你怎麼處理?",
            ],
        },
    ],
    "candidate-or-employee-advocacy": [
        {
            "q": "描述一次你為候選人或員工向用人主管或 leader 提出異議的經驗。發生什麼事?",
            "look_for": "願意向上倡議、以證據為基礎、優雅地堅持立場",
            "probes": [
                "核心分歧是什麼?",
                "你如何論述?",
                "最後如何收場?",
            ],
        },
    ],
    "stakeholder-influence": [
        {
            "q": "請分享一次你必須改變 leader 對某個人事決策看法的經驗。那是怎麼進行的?",
            "look_for": "尊重地說服、以證據優於情緒、耐心、維護關係",
            "probes": [
                "對方一開始的立場是什麼?",
                "什麼數據或故事打動了他?",
                "你會用同樣的方式再做一次嗎?",
            ],
        },
    ],

    # =========================================================================
    # Customer Success — Q2 變體
    # =========================================================================
    "customer-advocacy": [
        {
            "q": "請分享一次你為客戶向產品或工程部門強力爭取修復的經驗。你如何建立論述?",
            "look_for": "清楚陳述客戶影響、理解內部聽眾、為優先序做交換",
            "probes": [
                "你如何量化或質化痛點?",
                "反對論點是什麼?",
                "最後修復對客戶的影響是什麼?",
            ],
        },
    ],
    "de-escalation": [
        {
            "q": "描述一個生氣的客戶因為你的處理方式變成開心客戶的經驗。前五分鐘你做了什麼?",
            "look_for": "先聽再修、承擔但不亂承諾、具體的後續追蹤",
            "probes": [
                "對方真正需要的是什麼?(跟他們要求的不一樣)",
                "第一小時、一天、一週你做了什麼?",
                "他們現在還是客戶嗎?",
            ],
        },
    ],
    "retention-mindset": [
        {
            "q": "請分享一個瀕臨流失、最後被你留住的客戶。你注意到什麼訊號?做了什麼?",
            "look_for": "對早期預警有意識、主動介入、處理根本原因而非表象",
            "probes": [
                "你什麼時候第一次看到風險?",
                "流失風險的根本原因是什麼?",
                "長期的解法是什麼?",
            ],
        },
    ],

    # =========================================================================
    # Research — Q2 變體
    # =========================================================================
    "scientific-rigor": [
        {
            "q": "描述一次 peer review 或重現實驗促使你修改結論的經驗。那個過程浮出了什麼?",
            "look_for": "對批評開放、區分方法問題與呈現問題、智識誠實",
            "probes": [
                "reviewer 具體抓到了什麼?",
                "你下一個研究因此改變了什麼?",
                "現在你如何預先避免這類問題?",
            ],
        },
    ],
    "research-communication": [
        {
            "q": "請分享一次你必須向不熟你領域詞彙的對象解釋研究的經驗。你如何搭橋?",
            "look_for": "類比、尊重聽眾的智商、分辨術語與實質",
            "probes": [
                "你砍掉了什麼?保留了什麼?",
                "你怎麼確認對方聽懂了?",
                "當對方眼神開始渙散時你會拿出什麼?",
            ],
        },
    ],
    "long-horizon-thinking": [
        {
            "q": "描述一個你多年來持續推進、即使可見進度緩慢的研究方向。你如何保持務實與有產出?",
            "look_for": "清楚的研究問題、階段性里程碑、誠實的自我檢查、非妄想的韌性",
            "probes": [
                "你如何區分堅持與固執?",
                "是什麼讓你持續下去?",
                "什麼訊號會告訴你該停下?",
            ],
        },
    ],

    # =========================================================================
    # Legal — Q2 變體
    # =========================================================================
    "legal-reasoning": [
        {
            "q": "請分享一次你必須在先例稀少或模糊的情況下建立法律立場的經驗。你如何展開?",
            "look_for": "從相關案例做結構化類比、誠實衡量論點強度、陳列替代方案",
            "probes": [
                "最強的反方立場是什麼?",
                "你如何向客戶溝通不確定性?",
                "它最後站得住嗎?",
            ],
        },
    ],
    "risk-assessment": [
        {
            "q": "描述一個法律答案是「看情況」的商業請求。你如何協助業務決策?",
            "look_for": "把風險翻譯成商業語言、有結構的選項與取捨、不躲在「不行」後面",
            "probes": [
                "你如何向非法律人框架這個風險?",
                "你提出了什麼緩解措施?",
                "他們選了什麼?你學到什麼?",
            ],
        },
    ],
    "client-counseling": [
        {
            "q": "請分享一次客戶情感上很執著、但在法律上有風險的事情。你如何諮商他?",
            "look_for": "主動聆聽、重新框架、在守住底線的同時維護關係、留下紀錄",
            "probes": [
                "他真正的動機是什麼?",
                "你如何轉向卻不關掉對話?",
                "你留下了什麼紀錄?",
            ],
        },
    ],

    # =========================================================================
    # Healthcare — Q2 變體
    # =========================================================================
    "patient-safety": [
        {
            "q": "請分享一次你明知會讓自己不自在、但還是把安全疑慮往上呈報的經驗。結果如何?",
            "look_for": "勇氣、清楚的紀錄、依循流程、把病人放在階層之上",
            "probes": [
                "是什麼讓你有把握這值得升級?",
                "你如何應對對方的反應?",
                "整個系統從中學到什麼?",
            ],
        },
    ],
    "clinical-judgment": [
        {
            "q": "描述一個教科書答案不適用於眼前病人的案例。你怎麼做?",
            "look_for": "知道何時信任流程、何時靠模式識別、願意會診、謙虛",
            "probes": [
                "哪裡跟標準案例不符?",
                "你找了誰會診?多快?",
                "結果如何?",
            ],
        },
    ],
    "empathy-under-pressure": [
        {
            "q": "請分享一次你必須向病人或家屬傳達壞消息、同時還要管理自己壓力的經驗。你如何穩住自己?",
            "look_for": "自我察覺、放慢對話節奏、提供具體的後續步驟、後續追蹤",
            "probes": [
                "走進去之前你做了什麼?",
                "你如何讀現場的氣氛?",
                "你最後留給他們什麼?",
            ],
        },
    ],

    # =========================================================================
    # 缺口補齊 — 原本沒有 template 的職能(Q1)
    # =========================================================================
    "design-systems": [
        {
            "q": "請分享一個你建立或顯著貢獻過的 design system。你在彈性與一致性之間做了什麼取捨?",
            "look_for": "系統性思考、貢獻模式、採用策略、版本化、無障礙從一開始就納入",
            "probes": [
                "你如何讓其他 designer 或 engineer 採用它?",
                "你刻意留了什麼彈性?為什麼?",
                "如果重來,你會重新設計什麼?",
            ],
        },
    ],
    "iteration": [
        {
            "q": "描述一個你出了 v1、然後根據回饋在 v2 做了有意義修改的設計。你改變了什麼?為什麼?",
            "look_for": "對回饋循環保持開放、能從初始想法抽離、以證據驅動迭代",
            "probes": [
                "什麼訊號觸發了修改?",
                "你保留了什麼?捨棄了什麼?",
                "你如何判斷迭代可以停了?",
            ],
        },
    ],
    "audience-understanding": [
        {
            "q": "請分享一次你大幅調整受眾分眾,結果改變了行銷活動或產品結果的經驗。你學到什麼?",
            "look_for": "以研究為基礎的分眾(不是人口統計的捷徑)、具體的轉向、清楚的因果解讀",
            "probes": [
                "你原本的分眾是什麼?",
                "什麼數據或對話改變了它?",
                "你如何驗證新的分眾是真的有效?",
            ],
        },
    ],
    "cross-channel-execution": [
        {
            "q": "描述一個你負責的多通路活動。你如何在維持訊息一致的同時,順應每個通路的強項?",
            "look_for": "通路導向的調整而非複製貼上、一致的敘事核心、跨通路的衡量",
            "probes": [
                "哪個通路需要最大的調整?為什麼?",
                "你如何衡量跨通路的歸因?",
                "你會改變什麼?",
            ],
        },
    ],
    "brand-stewardship": [
        {
            "q": "請分享一次有人提議一個會帶來短期成效、但會傷害品牌的戰術的經驗。你如何處理?",
            "look_for": "清楚陳述品牌是長期資產、能提供替代方案、守住底線",
            "probes": [
                "那個捷徑是什麼?為什麼誘人?",
                "你如何讓 stakeholder 真正感受到長期代價?",
                "你提議的替代方案是什麼?",
            ],
        },
    ],
    "pipeline-management": [
        {
            "q": "請分享一個你的 pipeline 預測明顯失準的季度。你從流程中學到什麼?",
            "look_for": "誠實面對失誤、對預測流程做結構性改變、對 stage 定義保持紀律",
            "probes": [
                "失準的是量、速度還是轉換率?",
                "哪個預測假設破掉了?",
                "現在你預測的方式有什麼不同?",
            ],
        },
    ],
    "objection-handling": [
        {
            "q": "描述一個客戶的反對是真正的反對 — 不是表面理由的案子。你如何挖到底?",
            "look_for": "主動聆聽、重新框架、耐心、以證據為本的反論",
            "probes": [
                "你怎麼看出表面理由不是真正的反對?",
                "他們真正在意的是什麼?",
                "最後這個案子成交了嗎?",
            ],
        },
    ],
    "customer-success": [
        {
            "q": "請分享一個客戶的長期成功需要犧牲短期營收的經驗。你如何在內部建立論述?",
            "look_for": "以 lifetime value 思考、願意對抗季度壓力、清楚的客戶優先理由",
            "probes": [
                "短期代價是什麼?",
                "你如何取得核准?",
                "這個長期賭注有回報嗎?",
            ],
        },
    ],
    "systems-thinking": [
        {
            "q": "描述一次在營運某一環的修復,在別處造成了新問題的經驗。你如何診斷並解決?",
            "look_for": "對二階效應有意識、看得見回饋循環、願意超越局部原因觀察",
            "probes": [
                "什麼訊號先告訴你這個修復有副作用?",
                "你如何畫出這個連鎖反應?",
                "你在流程中加了什麼,讓下次可以更早抓到?",
            ],
        },
    ],
    "compliance-mindset": [
        {
            "q": "請分享一次你因為控制或政策而必須對業務請求說不、但同時仍協助他們達成目標的經驗。你怎麼做?",
            "look_for": "知道控制的意圖(而非只是條文)、提供替代方案、堅定但不對立",
            "probes": [
                "你如何解釋這個控制存在的原因?",
                "你提出了什麼替代方案?",
                "對方的關係後來如何?",
            ],
        },
    ],
    "analytical-rigor": [
        {
            "q": "描述一次你做的分析,如果你停在初步結果就會誤導。是什麼讓你繼續挖?",
            "look_for": "對初步結果保持懷疑、對混淆因子有意識、結構化的 robustness check",
            "probes": [
                "初步結果是什麼?為什麼會誤導?",
                "更深入的分析顯示了什麼?",
                "現在你如何防止自己發表過早的結論?",
            ],
        },
    ],
    "process-design": [
        {
            "q": "請分享一個你設計或重新設計的 HR 流程。你如何在可規模化與不淪為官僚之間取得平衡?",
            "look_for": "以人為本的設計、明確的所有權、輕量預設、可衡量的成果",
            "probes": [
                "你從原版中移除或簡化了什麼?",
                "推行前你如何測試這個流程?",
                "你如何知道它還在運作?",
            ],
        },
    ],
    "data-informed-people-decisions": [
        {
            "q": "描述一次人事決策中,數據與直覺指向相反方向的經驗。你如何權衡?",
            "look_for": "尊重兩種訊號、意識到指標遺漏的部分、對決定負責",
            "probes": [
                "數據在說什麼?",
                "直覺是基於什麼?",
                "事後看,哪一邊比較對?",
            ],
        },
    ],
    "proactive-outreach": [
        {
            "q": "請分享一次客戶還沒找你、你就先主動聯繫客戶的經驗。是什麼觸發了聯繫?結果如何?",
            "look_for": "清楚解讀訊號、時機抓得好、不是流於形式的 check-in",
            "probes": [
                "什麼訊號告訴你時機到了?",
                "你如何開啟這個對話?",
                "客戶說他們最感謝什麼?",
            ],
        },
    ],
    "cross-team-translation": [
        {
            "q": "描述一次你必須把客戶的挫折翻譯成工程或產品可以行動的訊號。你如何搭這座橋?",
            "look_for": "對兩邊都有同理、重新框架而不遺失訊號、有成效的交接",
            "probes": [
                "如果你沒搭橋,什麼會在翻譯中流失?",
                "你對每一邊用什麼不同的語言?",
                "訊息有傳達到嗎?",
            ],
        },
    ],
    "interdisciplinary-collaboration": [
        {
            "q": "請分享一次另一個領域的合作者對你的方法論提出質疑的研究經驗。你如何回應?",
            "look_for": "以好奇取代防衛、學習另一個領域的規範、有成效的整合",
            "probes": [
                "核心的方法論差異是什麼?",
                "你從他們的觀點學到什麼?",
                "最終的研究如何反映兩個領域?",
            ],
        },
    ],
    "experimental-design": [
        {
            "q": "描述一個你必須在理想設計與現實限制間取捨的研究。你犧牲了什麼?保護了什麼?",
            "look_for": "對設計中承重的部分保持嚴謹、對結論的範圍有明確界線、在限制中仍有創意",
            "probes": [
                "最強的限制是什麼?",
                "你加了什麼分析來確認這個取捨沒破壞推論?",
                "有更多資源時你會怎麼做?",
            ],
        },
    ],
    "regulatory-navigation": [
        {
            "q": "請分享一次新法規或新解釋影響到你所支援的業務的經驗。你如何幫助他們適應?",
            "look_for": "保持對法規的掌握、務實翻譯、清楚的時程、承擔執行責任",
            "probes": [
                "你第一次怎麼聽到這個改變?",
                "適應過程中最難的是什麼?",
                "你如何確保它真的落實?",
            ],
        },
    ],
    "ethical-judgment": [
        {
            "q": "描述一個你的專業或倫理義務與客戶或同事的需求產生張力的情境。你怎麼處理?",
            "look_for": "清楚掌握相關義務、有勇氣說出口、顧及關係、留下紀錄",
            "probes": [
                "在這個情境中的具體義務是什麼?",
                "你如何提出來?",
                "最後如何化解?",
            ],
        },
    ],
    "interdisciplinary-teamwork": [
        {
            "q": "請分享一次你與其他臨床人員 — 醫師、專科、藥師 — 共同照護一位複雜病人的經驗。你如何讓它運作?",
            "look_for": "清楚的交接、跨角色的尊重溝通、以病人為中心、主動 close the loop",
            "probes": [
                "哪裡協調差點斷掉?",
                "你如何處理兩位臨床人員之間的分歧?",
                "你會如何改善交接流程?",
            ],
        },
    ],
    "compliance-and-documentation": [
        {
            "q": "請分享一次你的紀錄抓到了問題 — 或反過來,不完整的紀錄造成了問題的經驗。你學到什麼?",
            "look_for": "尊重紀錄是照護的一部分而非官僚、注重細節、推動系統性改善",
            "probes": [
                "具體的缺口或抓到的是什麼?",
                "你如何不帶指責地提出?",
                "因此改變了什麼流程?",
            ],
        },
    ],
    "organizational-design": [
        {
            "q": "描述一次你為了改善成果而改變團隊結構 — 重組、拆分、合併 — 的經驗。你如何決定?結果如何?",
            "look_for": "清楚診斷根本問題、願意承擔短期痛、溝通理由、衡量成果",
            "probes": [
                "你考慮過但排除的替代方案是什麼?",
                "你如何處理對人的影響?",
                "這個改變達成你希望的結果了嗎?",
            ],
        },
    ],
}
