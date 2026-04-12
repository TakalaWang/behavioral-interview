#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
generate-questions.py — Generate a behavioral interview question bank
for a given job title, seniority level, and industry.

Usage:
    uv run scripts/generate-questions.py --title "Senior Software Engineer" --level senior --industry tech
    uv run scripts/generate-questions.py --title "Product Manager" --level mid --output question-bank.md
    uv run scripts/generate-questions.py --list-roles
    uv run scripts/generate-questions.py --list-competencies

Exit codes:
    0 - Success
    1 - Invalid arguments
    2 - Unknown role category (try --list-roles)
"""

import argparse
import json
import re
import sys
from pathlib import Path


def parse_linkedin_url(url: str) -> dict | None:
    """Extract structured info from a LinkedIn URL without fetching the page.

    Returns a dict with keys:
        url_type: "jobs" | "profile" | "company" | "unknown"
        title: extracted job title (for jobs URLs with a slug), or None
        company: extracted company (for jobs URLs), or None
        hint: str — guidance for the caller on what to do next

    Does NOT hit the network. LinkedIn ToS forbids automated scraping, so
    this parser only extracts what can be read from the URL structure itself.
    For URLs where a title can't be derived (e.g. profile URLs), the caller
    is expected to fetch the page via whatever tools the running agent has
    (WebFetch, browser automation) or ask the user to paste the title.
    """
    url = url.strip()
    # Basic shape check
    m = re.match(r"^https?://([a-z]{2,3}\.)?linkedin\.com/(.+)$", url, re.IGNORECASE)
    if not m:
        return None
    path = m.group(2).rstrip("/")
    parts = path.split("?")[0].split("#")[0].split("/")
    # Jobs URL: /jobs/view/<slug>-<id> or /jobs/view/<id>
    if len(parts) >= 3 and parts[0] == "jobs" and parts[1] == "view":
        slug = parts[2]
        # Slug format is typically "senior-software-engineer-at-google-inc-1234567890"
        # Strip trailing numeric id
        slug_no_id = re.sub(r"-\d+$", "", slug)
        title = None
        company = None
        if "-at-" in slug_no_id:
            title_slug, _, company_slug = slug_no_id.partition("-at-")
            title = title_slug.replace("-", " ").title()
            company = company_slug.replace("-", " ").title()
        elif slug_no_id and not slug_no_id.isdigit():
            title = slug_no_id.replace("-", " ").title()
        return {
            "url_type": "jobs",
            "title": title,
            "company": company,
            "hint": (
                "Parsed job title from URL slug. If the title looks wrong, "
                "pass --title directly with the correct text."
                if title else
                "Could not parse a slug from this jobs URL. Have your agent "
                "fetch the page and re-run with --title."
            ),
        }
    # Profile URL: /in/<username>
    if len(parts) >= 2 and parts[0] == "in":
        return {
            "url_type": "profile",
            "title": None,
            "company": None,
            "hint": (
                "LinkedIn profile URLs don't expose the job title in the URL "
                "itself. Have your agent fetch the page (WebFetch or browser) "
                "and re-run with --title, or ask the user for the current "
                "job title directly."
            ),
        }
    # Company URL: /company/<slug>
    if len(parts) >= 2 and parts[0] == "company":
        return {
            "url_type": "company",
            "title": None,
            "company": parts[1].replace("-", " ").title(),
            "hint": (
                "Company URL. Ask the user which role at this company they "
                "are interviewing for, then re-run with --title."
            ),
        }
    return {
        "url_type": "unknown",
        "title": None,
        "company": None,
        "hint": (
            "Unrecognized LinkedIn URL shape. Ask the user for the target "
            "job title as text and re-run with --title."
        ),
    }


def keyword_in_title(keyword: str, title_lower: str) -> bool:
    """Match a keyword against a lowercased title with word-boundary semantics.

    Multi-word phrases (containing a space) use plain substring match,
    so "of product" correctly matches "director of product".
    Single-token keywords use regex \\b word boundaries, so "cto" does
    NOT match "director" (which contains the letters c-t-o inside the word).
    """
    if " " in keyword or "-" in keyword:
        return keyword in title_lower
    return re.search(r"\b" + re.escape(keyword) + r"\b", title_lower) is not None

# Role category mapping: keyword -> category
ROLE_KEYWORDS = {
    "engineering": [
        "engineer", "engineering", "developer", "architect", "sre", "devops",
        "programmer", "data scientist", "ml engineer", "machine learning",
        "backend", "frontend", "fullstack", "full-stack", "ios", "android",
        "mobile", "security engineer", "qa", "test engineer", "infrastructure",
        "of engineering", "head of engineering", "cto",
    ],
    "product": [
        "product manager", "product owner", "tpm", "technical program manager",
        "product lead", "group product manager", "chief product",
        "of product", "head of product", "cpo",
    ],
    "design": [
        "designer", "ux", "ui", "visual designer", "product designer",
        "design lead", "creative director",
        "of design", "head of design",
    ],
    "marketing": [
        "marketing", "growth", "content", "seo", "brand", "demand generation",
        "performance marketing", "community manager",
        "of marketing", "head of marketing", "cmo",
    ],
    "sales": [
        "sales", "account executive", "bdr", "sdr", "revenue", "account manager",
        "business development",
        "of sales", "head of sales", "cro",
    ],
    "operations": [
        "operations", "program manager", "chief of staff", "analyst",
        "business operations", "revenue operations", "people operations",
        "of operations", "head of operations", "coo",
    ],
    "leadership": [
        "manager", "director", "vp", "vice president", "head of", "chief",
        "ceo", "cfo", "lead", "principal",
    ],
}

# Seniority detection keywords — single tokens get \b word-boundary match;
# multi-word phrases use substring match. Roman-numeral level markers are
# treated as standalone tokens. C-suite acronyms are checked in detect_seniority.
SENIORITY_KEYWORDS = {
    "junior": ["junior", "entry", "associate", "intern", "grad", "i"],
    "mid": ["mid", "ii"],
    "senior": ["senior", "sr", "iii"],
    "staff": ["staff", "principal", "distinguished", "iv"],
    "manager": ["manager", "lead"],
    "director": ["director", "head of"],
    "vp": ["vp", "vice president", "chief", "cto", "ceo", "cpo", "cmo",
           "cfo", "coo", "cro"],
}

# Competency definitions
UNIVERSAL_COMPETENCIES = {
    "communication": "Explaining ideas clearly, active listening, adjusting style",
    "problem-solving": "Breaking down ambiguous problems systematically",
    "collaboration": "Working effectively across teams and functions",
    "adaptability": "Handling change and ambiguity gracefully",
    "ownership": "Taking initiative beyond assigned scope",
    "growth-mindset": "Seeking feedback, learning from mistakes",
    "conflict-resolution": "Navigating disagreements constructively",
}

ROLE_COMPETENCIES = {
    "engineering": {
        "technical-decision-making": "Evaluating trade-offs, choosing solutions",
        "system-design": "Designing scalable, maintainable systems",
        "code-quality": "Writing clean, tested, reviewable code",
        "debugging": "Systematic troubleshooting under pressure",
        "technical-mentorship": "Leveling up teammates",
    },
    "product": {
        "customer-empathy": "Deep understanding of user needs",
        "prioritization": "Making data-informed trade-off decisions",
        "strategic-thinking": "Connecting decisions to business outcomes",
        "stakeholder-management": "Balancing competing interests",
        "data-driven": "Using metrics to validate hypotheses",
    },
    "design": {
        "design-thinking": "Applying human-centered design processes",
        "user-research": "Translating research into design decisions",
        "visual-communication": "Presenting rationale to non-designers",
        "design-systems": "Building scalable design systems",
        "iteration": "Incorporating feedback rapidly",
    },
    "marketing": {
        "creative-strategy": "Developing compelling narratives",
        "analytical-thinking": "Measuring and optimizing performance",
        "audience-understanding": "Segmenting and targeting effectively",
        "cross-channel-execution": "Coordinating across channels",
        "brand-stewardship": "Maintaining brand consistency",
    },
    "sales": {
        "relationship-building": "Developing trust with prospects",
        "negotiation": "Finding mutually beneficial outcomes",
        "pipeline-management": "Forecasting deal flow",
        "objection-handling": "Addressing concerns with evidence",
        "customer-success": "Ensuring long-term value",
    },
    "operations": {
        "process-optimization": "Eliminating inefficiencies",
        "cross-functional-coordination": "Orchestrating work across teams",
        "risk-management": "Anticipating operational risks",
        "execution-rigor": "Delivering projects on time",
        "systems-thinking": "Understanding cascading effects",
    },
    "leadership": {
        "team-building": "Hiring and developing talent",
        "strategic-vision": "Setting long-term direction",
        "performance-management": "Coaching and holding accountable",
        "organizational-design": "Structuring teams for impact",
        "change-management": "Leading through transformation",
    },
}

# Question templates: competency -> list of question templates
QUESTION_TEMPLATES = {
    "communication": [
        {
            "q": "Tell me about a time you had to explain a complex technical or strategic concept to a non-technical audience. How did you approach it?",
            "look_for": "Audience awareness, use of analogies, checking for understanding",
            "probes": [
                "How did you know if they understood?",
                "What adjustments did you make mid-conversation?",
                "What would you do differently next time?",
            ],
        },
        {
            "q": "Describe a situation where miscommunication caused a significant problem. How did you handle it?",
            "look_for": "Ownership of the miscommunication, specific corrective actions, systemic fixes",
            "probes": [
                "Looking back, what was the root cause?",
                "How did you rebuild trust with affected parties?",
                "What process changes did you implement?",
            ],
        },
    ],
    "problem-solving": [
        {
            "q": "Walk me through a complex problem you solved that others had struggled with. What made the difference?",
            "look_for": "Structured approach, novel insight, attention to root cause vs. symptoms",
            "probes": [
                "What did others try that didn't work?",
                "How did you validate your solution?",
                "What alternatives did you consider?",
            ],
        },
        {
            "q": "Tell me about a time you had to make a decision with incomplete information. How did you approach it?",
            "look_for": "Identifying key uncertainties, setting decision criteria, managing risk",
            "probes": [
                "What information did you wish you had?",
                "How did you plan for being wrong?",
                "What was the outcome?",
            ],
        },
    ],
    "collaboration": [
        {
            "q": "Describe a cross-functional project where you worked with people from very different disciplines. What challenges came up?",
            "look_for": "Bridging vocabulary/mental models, establishing shared goals, conflict handling",
            "probes": [
                "How did you align on priorities?",
                "Where did the disciplines clash, and how was it resolved?",
                "What did you learn about working with that function?",
            ],
        },
        {
            "q": "Tell me about a time you had to work with someone whose working style was very different from yours.",
            "look_for": "Adaptability, perspective-taking, finding common ground",
            "probes": [
                "What did you try that didn't work?",
                "How did the relationship evolve?",
                "What would you do differently?",
            ],
        },
    ],
    "adaptability": [
        {
            "q": "Tell me about a time when project scope or priorities changed significantly mid-stream. How did you respond?",
            "look_for": "Emotional regulation, re-planning, communicating change to stakeholders",
            "probes": [
                "What did you feel at the time?",
                "How did you communicate the change?",
                "What did you abandon vs. preserve?",
            ],
        },
        {
            "q": "Describe a situation where you had to learn something new quickly to meet a deadline.",
            "look_for": "Learning strategy, prioritization of knowledge, asking for help",
            "probes": [
                "How did you decide what to learn first?",
                "Who did you consult?",
                "What shortcuts helped vs. hurt?",
            ],
        },
    ],
    "ownership": [
        {
            "q": "Tell me about a time you took on a problem that wasn't technically your responsibility. Why did you step in?",
            "look_for": "Sense of stewardship, judgment on when to intervene, outcome",
            "probes": [
                "How did you decide it was worth your time?",
                "How did the actual owner react?",
                "Would you do it again?",
            ],
        },
        {
            "q": "Describe the biggest mistake you've made professionally. What did you do about it?",
            "look_for": "Accountability, corrective action, learning, prevention of recurrence",
            "probes": [
                "When did you realize it was a mistake?",
                "Who did you tell and when?",
                "How has this changed your behavior since?",
            ],
        },
    ],
    "growth-mindset": [
        {
            "q": "Tell me about the most challenging feedback you've received. How did you respond?",
            "look_for": "Openness to criticism, specific behavioral change, follow-up",
            "probes": [
                "What was your immediate reaction vs. later reflection?",
                "What specifically did you change?",
                "How did you verify you'd improved?",
            ],
        },
        {
            "q": "Describe a skill you developed specifically because you recognized a gap. How did you approach it?",
            "look_for": "Self-awareness, deliberate practice, measurable improvement",
            "probes": [
                "How did you identify the gap?",
                "What was your learning plan?",
                "How do you know you've improved?",
            ],
        },
    ],
    "conflict-resolution": [
        {
            "q": "Tell me about a professional disagreement you had with a colleague or manager. How did it play out?",
            "look_for": "Respectful disagreement, evidence-based argument, acceptance of outcome",
            "probes": [
                "What was the core of the disagreement?",
                "How did you try to find common ground?",
                "How did it resolve, and what did you learn?",
            ],
        },
    ],
    # Engineering-specific
    "technical-decision-making": [
        {
            "q": "Walk me through a significant technical decision you made. What factors did you weigh?",
            "look_for": "Trade-off analysis, stakeholder input, long-term thinking",
            "probes": [
                "What alternatives did you consider and reject?",
                "How did you validate your choice?",
                "What would you decide differently today?",
            ],
        },
    ],
    "system-design": [
        {
            "q": "Describe a system you designed that had to scale or evolve significantly over time. What did you get right and wrong?",
            "look_for": "Understanding of growth vectors, appropriate abstractions, pragmatism",
            "probes": [
                "What assumptions held up? Which didn't?",
                "What would you build differently now?",
                "How did you handle technical debt?",
            ],
        },
    ],
    "code-quality": [
        {
            "q": "Tell me about a time you had to choose between shipping fast and maintaining code quality. How did you decide?",
            "look_for": "Context-dependent judgment, communication of trade-offs, follow-through",
            "probes": [
                "Who did you involve in the decision?",
                "Did you incur technical debt? How did you track it?",
                "What was the outcome?",
            ],
        },
    ],
    "debugging": [
        {
            "q": "Walk me through the most difficult bug you've debugged. What was your process?",
            "look_for": "Systematic investigation, hypothesis testing, learning from failures",
            "probes": [
                "What was your initial hypothesis? Why was it wrong?",
                "What tools or techniques were most useful?",
                "How did you prevent similar bugs?",
            ],
        },
    ],
    "technical-mentorship": [
        {
            "q": "Tell me about a time you helped a teammate grow. What did you do specifically?",
            "look_for": "Tailored approach, measurable growth, patient investment",
            "probes": [
                "How did you identify what they needed?",
                "What techniques worked vs. didn't?",
                "How did the relationship evolve?",
            ],
        },
    ],
    # Product-specific
    "customer-empathy": [
        {
            "q": "Describe a time you advocated for a user need that wasn't reflected in the data. How did you make the case?",
            "look_for": "Qualitative insight, storytelling with evidence, stakeholder persuasion",
            "probes": [
                "How did you discover this need?",
                "What resistance did you face?",
                "What was the outcome?",
            ],
        },
    ],
    "prioritization": [
        {
            "q": "Tell me about a time you had to say no to an important stakeholder. How did you handle it?",
            "look_for": "Framework for trade-offs, transparent communication, maintaining relationship",
            "probes": [
                "What criteria did you use?",
                "How did the stakeholder respond?",
                "What did you commit to in exchange?",
            ],
        },
    ],
    "strategic-thinking": [
        {
            "q": "Walk me through a product decision where short-term and long-term goals were in tension. How did you resolve it?",
            "look_for": "Long-term vision, willingness to make unpopular choices, outcome tracking",
            "probes": [
                "How did you align stakeholders?",
                "What short-term pain did you accept?",
                "Has the long-term bet paid off?",
            ],
        },
    ],
    "stakeholder-management": [
        {
            "q": "Tell me about managing a situation where engineering, sales, and customer success all wanted different things.",
            "look_for": "Negotiation, finding shared objectives, transparent trade-offs",
            "probes": [
                "How did you surface the conflict?",
                "What did each side give up?",
                "How do those teams see you now?",
            ],
        },
    ],
    "data-driven": [
        {
            "q": "Describe a time when data contradicted your intuition. What did you do?",
            "look_for": "Intellectual honesty, investigating both data and intuition, updating beliefs",
            "probes": [
                "How did you validate the data?",
                "What ended up being correct?",
                "How did this change how you approach decisions?",
            ],
        },
    ],
    # Design-specific
    "design-thinking": [
        {
            "q": "Walk me through your design process for a recent project from problem to solution.",
            "look_for": "User-centered approach, divergent exploration, informed convergence",
            "probes": [
                "How did you frame the problem?",
                "What ideas did you reject and why?",
                "How did you validate the solution?",
            ],
        },
    ],
    "user-research": [
        {
            "q": "Tell me about a research insight that significantly changed your design direction.",
            "look_for": "Openness to being wrong, synthesis of findings, actionable translation",
            "probes": [
                "What did you expect to find?",
                "How did you convince stakeholders to pivot?",
                "What would you research differently?",
            ],
        },
    ],
    "visual-communication": [
        {
            "q": "Describe a time you had to present your design rationale to skeptical stakeholders.",
            "look_for": "Clear narrative, grounding in user needs, handling objections",
            "probes": [
                "What objections came up?",
                "How did you respond in the moment?",
                "What would you prepare differently?",
            ],
        },
    ],
    # Leadership-specific
    "team-building": [
        {
            "q": "Tell me about the best team you built or led. What made it effective?",
            "look_for": "Intentional hiring, complementary skills, psychological safety, outcomes",
            "probes": [
                "What was your hiring philosophy?",
                "How did you handle underperformance?",
                "What would you do differently now?",
            ],
        },
    ],
    "strategic-vision": [
        {
            "q": "Describe a vision you set for your team or organization. How did you arrive at it and communicate it?",
            "look_for": "Grounded in context, inspiring but realistic, translation to action",
            "probes": [
                "How did you test the vision before committing?",
                "What resistance did you face?",
                "How do you measure progress toward it?",
            ],
        },
    ],
    "performance-management": [
        {
            "q": "Tell me about managing someone who was underperforming. What did you do?",
            "look_for": "Early intervention, clarity of expectations, fairness, willingness to act",
            "probes": [
                "When did you first notice?",
                "What did you try before escalating?",
                "What was the outcome?",
            ],
        },
    ],
    "change-management": [
        {
            "q": "Walk me through leading a significant organizational change. What was hardest?",
            "look_for": "Stakeholder mapping, communication cadence, handling resistance",
            "probes": [
                "Who was most resistant and why?",
                "What did you underestimate?",
                "How would you approach it differently?",
            ],
        },
    ],
    # Sales-specific
    "relationship-building": [
        {
            "q": "Describe a long-term client relationship you built. How did you approach it?",
            "look_for": "Genuine investment, consistent value delivery, navigating changes",
            "probes": [
                "How did you establish trust initially?",
                "What challenges tested the relationship?",
                "How did it evolve over time?",
            ],
        },
    ],
    "negotiation": [
        {
            "q": "Tell me about a difficult negotiation where you found a win-win outcome. How did you get there?",
            "look_for": "Understanding counterparty interests, creativity, patience",
            "probes": [
                "What was the initial stuck point?",
                "What did you learn about their priorities?",
                "What trade-offs made the deal work?",
            ],
        },
    ],
    # Operations-specific
    "process-optimization": [
        {
            "q": "Describe a process you improved significantly. How did you identify and implement the change?",
            "look_for": "Root cause analysis, measurement, change management, sustained impact",
            "probes": [
                "How did you quantify the improvement?",
                "What resistance did you face?",
                "Has the improvement stuck?",
            ],
        },
    ],
    "execution-rigor": [
        {
            "q": "Tell me about a complex project you delivered on time and scope. What made it work?",
            "look_for": "Planning, risk management, communication, recovery from setbacks",
            "probes": [
                "What almost derailed it?",
                "How did you keep stakeholders informed?",
                "What would you improve?",
            ],
        },
    ],
    # Marketing-specific
    "creative-strategy": [
        {
            "q": "Tell me about a campaign you developed that really resonated with your audience. How did you come up with it?",
            "look_for": "Audience insight, creative originality, commercial grounding",
            "probes": [
                "What made you confident it would work?",
                "How did you measure success?",
                "What would you do differently?",
            ],
        },
    ],
    "analytical-thinking": [
        {
            "q": "Describe a campaign that didn't perform. What did you learn from the data?",
            "look_for": "Honest diagnosis, separating signal from noise, applying learning",
            "probes": [
                "What data did you examine?",
                "What was the root cause?",
                "How did this change your next campaign?",
            ],
        },
    ],
}


def detect_role_category(title: str) -> str:
    """Map a job title to a role category.

    Prefers functional category (engineering, product, etc.) over leadership,
    so titles like "VP of Engineering" or "Engineering Manager" map to
    "engineering" — the seniority level separately triggers leadership
    competencies in select_competencies().
    """
    title_lower = title.lower()
    # Check functional categories first — they carry more signal than "manager"/"vp" alone
    for category, keywords in ROLE_KEYWORDS.items():
        if category == "leadership":
            continue
        for kw in keywords:
            if keyword_in_title(kw, title_lower):
                return category
    # Fall back to leadership only if no functional category matched
    # (e.g., bare "Manager", "VP", "Director of Strategy")
    for kw in ROLE_KEYWORDS["leadership"]:
        if keyword_in_title(kw, title_lower):
            return "leadership"
    return "operations"  # default fallback


def detect_seniority(title: str, explicit: str | None = None) -> str:
    """Detect seniority level from title or explicit argument.

    Uses word-boundary matching so "ux designer" doesn't match the "i"
    token for junior, and "iii" only matches as a standalone word.
    """
    if explicit:
        return explicit.lower()
    title_lower = title.lower()
    # Check in priority order: highest first
    for level in ["vp", "director", "manager", "staff", "senior", "junior", "mid"]:
        for kw in SENIORITY_KEYWORDS[level]:
            if keyword_in_title(kw, title_lower):
                return level
    return "mid"


def select_competencies(category: str, level: str) -> list[str]:
    """Select 5-7 competencies based on role and seniority."""
    universal = ["communication", "problem-solving", "collaboration", "ownership"]

    # Adjust universal set by seniority
    if level in ("junior", "mid"):
        universal = ["communication", "problem-solving", "collaboration", "growth-mindset", "adaptability"]
    elif level in ("senior", "staff"):
        universal = ["communication", "problem-solving", "ownership", "conflict-resolution"]
    elif level in ("manager", "director", "vp"):
        universal = ["communication", "conflict-resolution", "ownership"]

    role_specific = list(ROLE_COMPETENCIES.get(category, {}).keys())

    # For leadership roles, prioritize leadership competencies over IC role competencies
    if level in ("manager", "director", "vp"):
        leadership = list(ROLE_COMPETENCIES.get("leadership", {}).keys())
        if category == "leadership":
            # Already leadership category; take top 4 directly
            role_specific = leadership[:4]
        else:
            # Mix leadership with one functional competency
            role_specific = leadership[:3] + [c for c in role_specific if c not in leadership][:1]
    else:
        # Take top 2-3 role competencies
        role_specific = role_specific[:3]

    # Deduplicate while preserving order
    seen = set()
    combined = []
    for c in universal + role_specific:
        if c not in seen:
            seen.add(c)
            combined.append(c)
    return combined


def generate_question_bank(title: str, level: str, industry: str, category: str,
                           competencies: list[str]) -> str:
    """Generate the markdown question bank."""
    from datetime import date
    today = date.today().isoformat()

    out = []
    out.append("# Behavioral Interview Question Bank\n")
    out.append("## Candidate Information")
    out.append(f"- **Target Role**: {title}")
    out.append(f"- **Role Category**: {category}")
    out.append(f"- **Seniority Level**: {level}")
    out.append(f"- **Industry**: {industry}")
    out.append(f"- **Generated Date**: {today}")
    out.append("")
    out.append("## Selected Competencies")
    out.append("| # | Competency | Category | Priority |")
    out.append("|---|---|---|---|")

    for i, comp in enumerate(competencies, 1):
        if comp in UNIVERSAL_COMPETENCIES:
            cat = "Universal"
        else:
            cat = f"{category.title()}-specific"
        priority = "Critical" if i <= 3 else "Important"
        out.append(f"| {i} | {comp} | {cat} | {priority} |")
    out.append("")

    # Generate questions per competency
    q_num = 1
    for comp in competencies:
        out.append(f"---\n")
        out.append(f"## Competency: {comp}")

        desc = UNIVERSAL_COMPETENCIES.get(comp) or \
               ROLE_COMPETENCIES.get(category, {}).get(comp) or \
               ROLE_COMPETENCIES.get("leadership", {}).get(comp, "")
        out.append(f"*{desc}*\n")

        templates = QUESTION_TEMPLATES.get(comp, [])
        if not templates:
            # Fallback generic question if no template exists
            out.append(f"### Q{q_num}: Tell me about a time you demonstrated {comp} in a meaningful way.")
            out.append(f"**Purpose**: Evaluate {comp}")
            out.append("**Look For**: Specific behavior, clear individual contribution, measurable outcome")
            out.append("")
            out.append("**Follow-Up Probes**:")
            out.append("1. What made this situation challenging?")
            out.append("2. What alternatives did you consider?")
            out.append("3. What did you learn?")
            out.append("")
            out.append("**Scoring Anchors**:")
            out.append("- 5: Concrete example with clear personal actions and measurable impact")
            out.append("- 3: Complete but lacks depth")
            out.append("- 1: Hypothetical or no clear example")
            out.append("")
            q_num += 1
            continue

        for tpl in templates:
            out.append(f"### Q{q_num}: {tpl['q']}")
            out.append(f"**Purpose**: Evaluate {comp}")
            out.append(f"**Look For**: {tpl['look_for']}")
            out.append("")
            out.append("**Follow-Up Probes**:")
            for j, probe in enumerate(tpl["probes"], 1):
                out.append(f"{j}. {probe}")
            out.append("")
            out.append("**Scoring Anchors**:")
            out.append("- 5: Rich STAR with quantified impact and clear personal ownership")
            out.append("- 3: Complete STAR but lacking specificity or depth")
            out.append("- 1: Hypothetical, team-only language, or no relevant example")
            out.append("")
            q_num += 1

    out.append("---\n")
    out.append("## Interview Flow Recommendations")
    out.append("- **Warm-up** (5 min): Start with a universal competency question — communication or collaboration")
    out.append("- **Core competencies** (30-40 min): Cover questions in priority order")
    out.append("- **Deep dive** (10-15 min): Spend extra time on the most critical competency")
    out.append("- **Candidate questions** (5-10 min): Reserve time for candidate's questions")
    out.append("")
    out.append("## Notes for Interviewer")
    out.append("- Use follow-up probes liberally — they reveal more than prepared answers")
    out.append("- Take notes on specific examples, not just impressions")
    out.append("- Record verbatim quotes when possible for report accuracy")
    out.append("- Watch for STAR completeness: Situation, Task, Action, Result")

    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(
        description="Generate a behavioral interview question bank",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--title", help="Job title (e.g., 'Senior Software Engineer')")
    parser.add_argument("--linkedin-url", help="LinkedIn job-posting or profile URL; the script parses "
                                                "the URL structure only and never fetches the page.")
    parser.add_argument("--level", help="Seniority level (junior, mid, senior, staff, manager, director, vp)")
    parser.add_argument("--industry", default="general", help="Industry context (default: general)")
    parser.add_argument("--output", "-o", help="Output file path (default: stdout)")
    parser.add_argument("--json", action="store_true", help="Output as JSON instead of Markdown")
    parser.add_argument("--list-roles", action="store_true", help="List available role categories")
    parser.add_argument("--list-competencies", action="store_true", help="List all competencies")
    parser.add_argument("--parse-url-only", action="store_true",
                        help="Parse --linkedin-url and print the extracted fields as JSON, then exit.")

    args = parser.parse_args()

    if args.list_roles:
        print("Available role categories:", file=sys.stderr)
        for cat in ROLE_KEYWORDS:
            print(f"  - {cat}: {', '.join(ROLE_KEYWORDS[cat][:3])}...", file=sys.stderr)
        return 0

    if args.list_competencies:
        print("Universal competencies:", file=sys.stderr)
        for comp, desc in UNIVERSAL_COMPETENCIES.items():
            print(f"  - {comp}: {desc}", file=sys.stderr)
        print("\nRole-specific competencies:", file=sys.stderr)
        for cat, comps in ROLE_COMPETENCIES.items():
            print(f"  [{cat}]", file=sys.stderr)
            for comp, desc in comps.items():
                print(f"    - {comp}: {desc}", file=sys.stderr)
        return 0

    # Handle --linkedin-url: try to extract a title from the URL structure
    url_info = None
    if args.linkedin_url:
        url_info = parse_linkedin_url(args.linkedin_url)
        if url_info is None:
            print(f"Error: --linkedin-url doesn't look like a LinkedIn URL: {args.linkedin_url}",
                  file=sys.stderr)
            return 1
        if args.parse_url_only:
            print(json.dumps(url_info, indent=2, ensure_ascii=False))
            return 0
        if url_info.get("title") and not args.title:
            # Use the parsed title as the default
            args.title = url_info["title"]
            print(f"Parsed title from LinkedIn URL: {args.title!r}", file=sys.stderr)
            if url_info.get("company"):
                print(f"  Company: {url_info['company']}", file=sys.stderr)

    if not args.title:
        if url_info and not url_info.get("title"):
            print("Error: Could not extract a job title from the LinkedIn URL.", file=sys.stderr)
            print(f"  Hint: {url_info['hint']}", file=sys.stderr)
            print("  You can pass --title directly once you know the target role.", file=sys.stderr)
            return 1
        print("Error: --title is required (or pass --linkedin-url for a jobs URL).", file=sys.stderr)
        print("Example: --title 'Senior Software Engineer'", file=sys.stderr)
        print("Example: --linkedin-url 'https://www.linkedin.com/jobs/view/senior-software-engineer-at-google-1234567890'", file=sys.stderr)
        print("Use --list-roles to see available role categories.", file=sys.stderr)
        return 1

    category = detect_role_category(args.title)
    level = detect_seniority(args.title, args.level)
    competencies = select_competencies(category, level)

    if args.json:
        output = json.dumps({
            "title": args.title,
            "category": category,
            "level": level,
            "industry": args.industry,
            "competencies": competencies,
            "questions": [
                {
                    "competency": comp,
                    "templates": QUESTION_TEMPLATES.get(comp, []),
                }
                for comp in competencies
            ],
        }, indent=2, ensure_ascii=False)
    else:
        output = generate_question_bank(args.title, level, args.industry, category, competencies)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Question bank written to {args.output}", file=sys.stderr)
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
