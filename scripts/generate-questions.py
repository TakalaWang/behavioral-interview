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

    This parser is offline only — it reads what it can from the URL string
    itself. When a title can't be derived (e.g. profile URLs), the calling
    agent should fetch the page with its own tools (WebFetch or browser)
    and re-run with --title.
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

    Multi-word phrases (containing a space or hyphen) use plain substring match,
    so "of product" correctly matches "director of product".

    Non-ASCII single-token keywords (e.g. CJK characters like "工程師") also use
    substring match — regex word boundaries (\\b) are ASCII-only in Python and
    behave unpredictably around non-ASCII characters, so we don't rely on them.

    ASCII single-token keywords use regex \\b word boundaries, so "cto" does
    NOT match "director" (which contains the letters c-t-o inside the word).
    """
    if " " in keyword or "-" in keyword:
        return keyword in title_lower
    if not keyword.isascii():
        return keyword in title_lower
    return re.search(r"\b" + re.escape(keyword) + r"\b", title_lower) is not None

# Role category mapping: keyword -> category
ROLE_KEYWORDS = {
    "engineering": [
        "engineer", "engineering", "developer", "architect", "sre", "devops",
        "programmer", "data scientist", "ml engineer", "machine learning",
        "backend", "frontend", "fullstack", "full-stack", "ios", "android",
        "mobile", "security engineer", "qa", "test engineer", "infrastructure",
        "of engineering", "head of engineering", "cto", "chief technology",
        # Tech/Technical Lead are IC-track engineering titles (the "lead"
        # ladder: Senior → Staff → Tech Lead → Principal), not people
        # management. Without these compound keywords, "Tech Lead" falls
        # through to the leadership category via bare "lead".
        "tech lead", "technical lead",
        # Common software engineer abbreviations (word-boundary matched,
        # so they don't collide with unrelated words):
        # - swe = Software Engineer (Google/Meta/Airbnb convention)
        # - sde = Software Development Engineer (Amazon convention)
        # - sdet = Software Development Engineer in Test
        # - eng = casual shorthand ("Sr Eng", "Eng. Manager", "Eng Lead")
        #   Safe because \beng\b doesn't match inside "engineering",
        #   "length", "strength" etc.
        "swe", "sde", "sdet", "eng",
        # Chinese keywords (substring match — no word boundaries in CJK)
        # "工程" alone catches 工程師/工程主管/工程經理 etc.
        # "技術長" = CTO (literally "Technology Chief").
        "工程", "開發", "程式設計", "架構師", "資料科學", "後端", "前端",
        "全端", "研發", "技術長",
    ],
    "product": [
        "product manager", "product owner", "tpm", "technical program manager",
        "product lead", "group product manager", "chief product",
        "of product", "head of product", "cpo",
        # Short-form PM abbreviations (word-boundary matched, so these don't
        # collide with "tpm" which stays in product anyway, or random "pm"
        # substrings inside other words).
        # "prod" covers "Prod Mgr" / "Prod Lead". Safe because \bprod\b
        # doesn't match inside "product" or "productivity".
        "pm", "apm", "gpm", "prod",
        # "產品長" = CPO (literally "Product Chief")
        "產品經理", "產品負責", "產品企劃", "產品長",
    ],
    "design": [
        "designer", "ux", "ui", "visual designer", "product designer",
        "design lead", "creative director",
        "of design", "head of design",
        "設計師", "設計總監", "視覺設計", "使用者體驗",
    ],
    "marketing": [
        "marketing", "growth", "content", "seo", "brand", "demand generation",
        "performance marketing", "community manager",
        "of marketing", "head of marketing", "cmo",
        # "mktg" is a casual shorthand for marketing in job titles.
        # Word-boundary matched so it only catches standalone "mktg".
        "mktg",
        # "行銷長" = CMO (literally "Marketing Chief")
        "行銷", "品牌", "成長", "內容", "社群經營", "行銷長",
    ],
    "sales": [
        # Note: bare "revenue" is intentionally NOT here — it was too broad
        # and caught "Revenue Operations Manager" (which is an operations
        # function, not sales) before operations' "revenue operations"
        # compound could match. Use compounds like "revenue manager" /
        # "chief revenue officer" instead.
        "sales", "account executive", "bdr", "sdr", "account manager",
        "business development", "revenue manager", "chief revenue officer",
        "of sales", "head of sales", "cro",
        "業務", "銷售", "客戶經理", "商務開發", "業務開發",
    ],
    # IMPORTANT: hr-people is checked BEFORE operations. Reason: hr-people
    # owns "people operations" / "people ops" as compound keywords, but
    # operations' bare "operations" would match "People Operations Manager"
    # first if ordered normally. Putting hr-people earlier lets the more
    # specific compound win. Same pattern as "data scientist" → engineering
    # stays in engineering because engineering is earlier in the iteration.
    "hr-people": [
        "recruiter", "talent acquisition", "hr business partner", "hrbp",
        "human resources", "people operations", "people ops",
        "talent management", "compensation", "learning and development",
        "l&d specialist", "chro", "of people", "head of people",
        "of hr", "head of hr",
        "chief hr", "chief human resources", "chief people",
        # "人資長" = CHRO (literally "HR Chief")
        "人資", "人力資源", "招募", "培訓", "薪酬", "人資長",
    ],
    "operations": [
        # Note: bare "analyst" is intentionally NOT here. It's too broad —
        # "Financial Analyst" belongs in finance, "Data Analyst" is fine as
        # operations but reaches it via default fallback (after all other
        # categories fail). Keeping "analyst" would capture "Financial
        # Analyst" before finance's "financial analyst" compound can match.
        "operations", "program manager", "chief of staff",
        "business operations", "revenue operations",
        "of operations", "head of operations", "coo", "chief operating",
        # "營運長" = COO (literally "Operations Chief")
        "營運", "專案經理", "幕僚長", "營運長",
    ],
    "finance": [
        "accountant", "accounting", "finance", "financial", "controller",
        "treasurer", "auditor", "bookkeeper", "fp&a", "financial analyst",
        "of finance", "head of finance", "cfo",
        "會計", "財務", "出納", "稽核", "財務長",
    ],
    "customer-success": [
        # Note: "account manager" is in sales (earlier iteration wins).
        # "support engineer" is caught by engineering (\bengineer\b). Both are
        # intentional defaults — override via --title if needed.
        "customer success", "customer support", "client success",
        "customer experience", "technical support",
        "implementation specialist", "onboarding specialist",
        "of customer success", "head of customer success",
        "客戶成功", "客戶支援", "客服", "導入顧問",
    ],
    "research": [
        # Pure research + academic + teaching roles. Distinguished from
        # engineering by scientific process, long-horizon work, publication
        # culture, and audience-oriented communication.
        # Note: "data scientist" stays in engineering (earlier iteration wins);
        # "research scientist" / bare "scientist" → research.
        "research scientist", "researcher", "postdoc", "post-doc",
        "postdoctoral", "principal investigator", "phd researcher",
        "research fellow", "lab lead", "lab manager",
        "scientist", "biostatistician",
        "of research", "head of research",
        # Academic faculty + K-12 teaching positions
        "professor", "lecturer", "teaching fellow", "teacher",
        # Chinese
        "研究員", "研究科學家", "博士後", "實驗室", "研發科學",
        "教授", "講師", "老師", "教師",
    ],
    "legal": [
        # In-house counsel, law firm attorneys, compliance/legal-ops.
        # Note: "compliance" alone could clash with other roles in some
        # companies (e.g. "Compliance Engineer" = engineering), but
        # engineering keywords check first so that case is handled.
        "counsel", "attorney", "lawyer", "paralegal", "litigation",
        "general counsel", "legal counsel", "corporate counsel",
        "in-house counsel", "compliance officer", "legal ops",
        "contract manager", "contracts specialist",
        "of legal", "head of legal", "chief legal",
        # Chinese
        # "法務長" = Chief Legal Officer
        "律師", "法務", "法遵", "合規", "顧問律師", "特助律師", "法務長",
    ],
    "healthcare": [
        # Clinical and allied health roles. Distinguished from research by
        # patient-care focus rather than investigation.
        # "clinical" alone is intentionally excluded — it mis-catches
        # "Clinical Trial Manager" (research/ops) and "Clinical Lead" (ambiguous).
        # Specific titles below are clearer.
        "nurse", "physician", "surgeon", "pharmacist",
        "medical technologist", "radiographer", "sonographer",
        "physical therapist", "occupational therapist", "dietitian",
        "respiratory therapist", "ekg technician",
        "medical assistant", "phlebotomist",
        # Note: "doctor" is ambiguous (could mean PhD) — omitted. Users
        # with a medical doctor should type "physician" or "surgeon".
        # Chinese
        "護理師", "醫師", "藥師", "醫檢師", "放射師", "營養師",
        "物理治療", "職能治療", "呼吸治療", "心理師",
    ],
    "leadership": [
        "manager", "director", "vp", "vice president", "head of", "chief",
        "ceo", "cfo", "lead", "principal",
        # Founders are almost always top-of-the-org-chart leadership roles.
        # "founder" alone or "co-founder" → leadership category. A
        # functional-founder title like "Founding Engineer" still goes to
        # engineering because the functional check runs first.
        "founder", "co-founder", "cofounder",
        # Chinese titles that are leadership-only when no functional area matches
        # (e.g. "總經理", "執行長"). Role-specific Chinese titles like "工程主管"
        # should match their functional category first; "主管" alone falls here.
        "總經理", "執行長", "副總", "主管", "創辦人", "共同創辦人",
    ],
}

# Seniority detection keywords — single tokens get \b word-boundary match;
# multi-word phrases use substring match. Roman-numeral level markers are
# treated as standalone tokens. C-suite acronyms are checked in detect_seniority.
# CJK keywords use substring match (see keyword_in_title).
SENIORITY_KEYWORDS = {
    "junior": ["junior", "jr", "entry", "associate", "intern", "grad", "i",
               "初級", "新進", "實習"],
    "mid": ["mid", "ii", "中級"],
    "senior": ["senior", "sr", "iii", "資深", "高級"],
    "staff": ["staff", "principal", "distinguished", "iv", "首席", "正職"],
    "manager": ["manager", "mgr", "lead", "主任", "組長", "經理", "主管"],
    "director": ["director", "dir", "head of", "總監", "處長", "協理"],
    "vp": ["vp", "vice president", "chief", "cto", "ceo", "cpo", "cmo",
           "cfo", "coo", "cro", "chro", "副總", "執行長", "總經理", "財務長",
           # Chinese C-suite with 長 suffix = Chief/Officer
           # 技術長=CTO, 產品長=CPO, 行銷長=CMO, 營運長=COO,
           # 人資長=CHRO, 法務長=Chief Legal Officer
           "技術長", "產品長", "行銷長", "營運長", "人資長", "法務長",
           # "general counsel" is typically a C-suite/VP-level legal role
           "general counsel",
           # Founders are top-of-the-org-chart by definition
           "founder", "cofounder", "創辦人"],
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
    "finance": {
        "accuracy-under-pressure": "Delivering precise numbers on tight deadlines",
        "financial-judgment": "Spotting anomalies, assessing materiality, managing risk",
        "business-partnership": "Translating finance into actionable business advice",
        "compliance-mindset": "Following controls without losing practical judgment",
        "analytical-rigor": "Structuring analyses that hold up to scrutiny",
    },
    "hr-people": {
        "empathy-and-discretion": "Handling sensitive situations with care and confidentiality",
        "candidate-or-employee-advocacy": "Balancing individual needs with company interests",
        "stakeholder-influence": "Moving hiring managers, leadership, and employees without formal authority",
        "process-design": "Building scalable HR processes that don't feel bureaucratic",
        "data-informed-people-decisions": "Using people data to guide decisions without over-relying on metrics",
    },
    "customer-success": {
        "customer-advocacy": "Championing customer needs inside the company",
        "de-escalation": "Turning upset customers into trusting partners",
        "proactive-outreach": "Anticipating problems before customers raise them",
        "cross-team-translation": "Bridging customer language and internal product/engineering language",
        "retention-mindset": "Optimizing for long-term value, not single transactions",
    },
    "research": {
        "scientific-rigor": "Hypothesis-driven investigation, empirical validation, intellectual honesty",
        "research-communication": "Publishing, presenting, translating findings for varied audiences",
        "long-horizon-thinking": "Sustaining focus and judgment on multi-year open questions",
        "interdisciplinary-collaboration": "Working productively across fields with different vocabularies and standards",
        "experimental-design": "Designing studies and experiments that actually answer the question",
    },
    "legal": {
        "legal-reasoning": "Constructing sound arguments grounded in statute, precedent, and practical effect",
        "risk-assessment": "Weighing legal exposure against business impact and materiality",
        "client-counseling": "Translating legal analysis into actionable business advice",
        "regulatory-navigation": "Staying current with evolving laws/regulations and applying them pragmatically",
        "ethical-judgment": "Recognizing and handling conflicts, privilege, and professional responsibility",
    },
    "healthcare": {
        "patient-safety": "Systematic error prevention, speaking up when something seems wrong",
        "clinical-judgment": "Making decisions under diagnostic uncertainty, knowing when to escalate",
        "empathy-under-pressure": "Maintaining compassionate care during emotionally difficult situations",
        "interdisciplinary-teamwork": "Coordinating with doctors, nurses, pharmacists, and specialists without ego",
        "compliance-and-documentation": "Meticulous charting, adherence to protocols, legal/regulatory awareness",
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
    "cross-functional-coordination": [
        {
            "q": "Tell me about a time you had to coordinate across multiple teams with competing priorities. How did you keep things moving?",
            "look_for": "Stakeholder mapping, clear communication cadence, escalation judgment, ownership without authority",
            "probes": [
                "Who were the key stakeholders and what did each of them care about most?",
                "Where did priorities actually conflict, and how did you broker a decision?",
                "What would you do differently next time to get alignment sooner?",
            ],
        },
    ],
    "risk-management": [
        {
            "q": "Describe a situation where you identified a significant operational risk before it became an incident. What did you do?",
            "look_for": "Proactive detection, structured assessment of likelihood/impact, concrete mitigations, clear communication to leadership",
            "probes": [
                "How did you first spot the risk — was it routine review or something unusual?",
                "How did you decide what to mitigate now vs. accept vs. escalate?",
                "What was the outcome, and how did it shape your monitoring going forward?",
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
    # Finance-specific
    "accuracy-under-pressure": [
        {
            "q": "Tell me about a time you delivered a financial close or analysis under a tight deadline. How did you ensure accuracy?",
            "look_for": "Structured checking process, knowing what to double-check vs. trust, handling last-minute corrections",
            "probes": [
                "What were the biggest risks of error?",
                "How did you catch mistakes before they went out?",
                "Was there a time you missed something — what happened?",
            ],
        },
    ],
    "financial-judgment": [
        {
            "q": "Describe a time you flagged a financial anomaly that others had overlooked. How did you investigate?",
            "look_for": "Skepticism backed by evidence, materiality judgment, tactful escalation",
            "probes": [
                "What triggered your suspicion?",
                "How did you validate before raising it?",
                "How did stakeholders react?",
            ],
        },
    ],
    "business-partnership": [
        {
            "q": "Tell me about a time you helped a non-finance leader make a better decision with financial analysis. What was the hardest part?",
            "look_for": "Translating numbers into narrative, challenging assumptions respectfully, delivering actionable insight",
            "probes": [
                "What was their initial plan?",
                "How did you frame the trade-off?",
                "Did they change course? Why or why not?",
            ],
        },
    ],
    # HR / People-specific
    "empathy-and-discretion": [
        {
            "q": "Describe a situation where you had to handle a sensitive employee concern. How did you balance empathy with company policy?",
            "look_for": "Active listening, appropriate confidentiality, clear but humane communication",
            "probes": [
                "What did the employee actually need vs. what they asked for?",
                "How did you protect their privacy while resolving the issue?",
                "What did you learn about handling similar situations?",
            ],
        },
    ],
    "stakeholder-influence": [
        {
            "q": "Tell me about a time you convinced a hiring manager or leader to change their approach — on a hiring decision, a compensation matter, or a people policy.",
            "look_for": "Using data and empathy together, not caving to pressure, long-term relationship preservation",
            "probes": [
                "What was their initial position?",
                "What evidence or framing shifted their view?",
                "How did the relationship look afterward?",
            ],
        },
    ],
    "candidate-or-employee-advocacy": [
        {
            "q": "Describe a time you had to advocate for a candidate or employee whose needs conflicted with what the business initially wanted. How did you navigate it?",
            "look_for": "Identifying win-win framings, knowing when to push vs. concede, protecting trust on both sides",
            "probes": [
                "What was the specific conflict?",
                "How did you raise it internally?",
                "What did you give up to get what you got?",
            ],
        },
    ],
    # Customer Success-specific
    "de-escalation": [
        {
            "q": "Tell me about the most upset customer you've worked with. How did you turn the situation around — or what did you learn if you couldn't?",
            "look_for": "Staying calm under attack, separating emotion from facts, concrete follow-through",
            "probes": [
                "What was their root frustration, not just the stated complaint?",
                "What did you promise, and did you deliver it?",
                "What would you do differently now?",
            ],
        },
    ],
    "customer-advocacy": [
        {
            "q": "Describe a time you pushed your own product or engineering team to change something based on customer feedback. What happened?",
            "look_for": "Synthesizing feedback into a clear ask, credibility with internal teams, measurable outcome",
            "probes": [
                "How many customers did you hear this from before escalating?",
                "How did engineering/product respond initially?",
                "What ultimately shipped — and did it help the customers?",
            ],
        },
    ],
    "retention-mindset": [
        {
            "q": "Tell me about an account you kept from churning. What were the warning signs and how did you intervene?",
            "look_for": "Early-warning sensitivity, structured intervention, long-term trust building",
            "probes": [
                "What first signaled the risk?",
                "What did you try, and what worked?",
                "Is that customer still with you? What made it stick?",
            ],
        },
    ],
    # Research-specific
    "scientific-rigor": [
        {
            "q": "Walk me through a time you got a result that was too good to be true — how did you stress-test it?",
            "look_for": "Suspicion of favorable results, explicit null-hypothesis thinking, willingness to invalidate own work",
            "probes": [
                "What were the most likely ways this could be an artifact?",
                "What sanity checks did you run before publishing or reporting it?",
                "Have you ever chosen NOT to publish something for this reason?",
            ],
        },
    ],
    "research-communication": [
        {
            "q": "Tell me about a time you had to explain your research to a very different audience — executives, clinicians, journalists, or a funding body. How did you adapt?",
            "look_for": "Audience awareness, avoiding jargon without losing fidelity, comfort with simplification",
            "probes": [
                "What did you cut, and what did you keep?",
                "What was the hardest concept to translate?",
                "How did you know if they understood?",
            ],
        },
    ],
    "long-horizon-thinking": [
        {
            "q": "Describe a research question you've stayed with for more than two years. What kept you focused through the slow periods?",
            "look_for": "Intrinsic motivation, tolerance for ambiguity, pivoting vs. abandoning distinction",
            "probes": [
                "When did you most doubt whether to continue?",
                "What milestones did you use to know you were still making progress?",
                "If you had to drop it tomorrow, what would you regret not doing?",
            ],
        },
    ],
    # Legal-specific
    "legal-reasoning": [
        {
            "q": "Walk me through a complex legal issue where the answer wasn't obvious. How did you approach it?",
            "look_for": "Structured analysis, weighing statute/precedent/practical effect, intellectual honesty about uncertainty",
            "probes": [
                "What were the strongest arguments on the side you disagreed with?",
                "Where did you land, and how confident were you?",
                "What would have changed your analysis?",
            ],
        },
    ],
    "risk-assessment": [
        {
            "q": "Tell me about a time you had to weigh a significant legal risk against a business opportunity. How did you handle the trade-off?",
            "look_for": "Quantifying exposure, business context understanding, clear recommendation vs. fence-sitting",
            "probes": [
                "What were the worst-case and best-case outcomes?",
                "How did you communicate the uncertainty to the business?",
                "What would you do differently if you saw the same situation again?",
            ],
        },
    ],
    "client-counseling": [
        {
            "q": "Describe a time you had to give a business client (internal or external) advice they didn't want to hear. How did you deliver it?",
            "look_for": "Empathy with the business goal, clear framing of risk, concrete alternatives rather than just 'no'",
            "probes": [
                "How did you prepare for the conversation?",
                "What alternatives did you offer?",
                "How was the relationship afterward?",
            ],
        },
    ],
    # Healthcare-specific
    "patient-safety": [
        {
            "q": "Tell me about a time you spoke up about a patient safety concern — even if it meant questioning a senior colleague or a standard procedure.",
            "look_for": "Willingness to escalate despite hierarchy, systematic thinking about errors, follow-through",
            "probes": [
                "What made you notice the issue?",
                "How did you raise it? Who did you tell?",
                "What changed as a result?",
            ],
        },
    ],
    "clinical-judgment": [
        {
            "q": "Describe a case where you faced significant diagnostic or treatment uncertainty. How did you decide what to do?",
            "look_for": "Gathering information systematically, knowing when to escalate or consult, avoiding premature closure",
            "probes": [
                "What were the top 2-3 possibilities you were weighing?",
                "Who did you consult, and when?",
                "How did the case turn out?",
            ],
        },
    ],
    "empathy-under-pressure": [
        {
            "q": "Tell me about a time you cared for a patient or family in a very difficult emotional situation. How did you manage your own response while staying present for them?",
            "look_for": "Genuine presence, boundaries that protect sustainability, seeking support when needed",
            "probes": [
                "What was hardest for you personally?",
                "How did you process the situation afterward?",
                "What would you do the same or differently?",
            ],
        },
    ],
}

# Traditional Chinese (zh-TW) templates for universal competencies only.
# Role-specific competencies fall back to English with a note.
QUESTION_TEMPLATES_ZH_TW = {
    "communication": [
        {
            "q": "請分享一次你必須向非技術背景的聽眾說明複雜技術或策略概念的經驗，你是怎麼做的？",
            "look_for": "對聽眾的理解、善用類比、確認對方是否理解",
            "probes": [
                "你怎麼知道對方有沒有聽懂？",
                "在過程中你有做出哪些即時調整？",
                "如果重來一次,你會怎麼做?",
            ],
        },
        {
            "q": "描述一次因為溝通不良而造成明顯問題的情境,你後來如何處理?",
            "look_for": "承擔溝通責任、具體的補救行動、系統性改進",
            "probes": [
                "事後回顧,根本原因是什麼?",
                "你如何重建受影響方的信任?",
                "你後續建立了哪些流程或機制來避免再發生?",
            ],
        },
    ],
    "problem-solving": [
        {
            "q": "請帶我走過一個你解決、但別人之前卡住的複雜問題。是什麼讓你能突破?",
            "look_for": "結構化方法、獨到觀點、從根本原因著手而非處理症狀",
            "probes": [
                "別人之前嘗試過什麼做法但行不通?",
                "你如何驗證你的解法是對的?",
                "你考慮過哪些其他方案?",
            ],
        },
        {
            "q": "分享一次你在資訊不完整的情況下必須做決策的經驗,你是怎麼處理的?",
            "look_for": "辨識關鍵不確定性、設定決策標準、管理風險",
            "probes": [
                "當時你最希望能有哪些額外資訊?",
                "你如何為決策錯誤做準備?",
                "結果如何?",
            ],
        },
    ],
    "collaboration": [
        {
            "q": "描述一次你與背景差異很大的其他職能一起合作的跨部門專案,過程中有什麼挑戰?",
            "look_for": "跨越詞彙與思維模式差異、建立共同目標、處理衝突",
            "probes": [
                "你們如何對齊優先順序?",
                "不同職能之間在哪裡產生摩擦?最後怎麼解決?",
                "從這次合作,你對這個職能有什麼新的認識?",
            ],
        },
        {
            "q": "請分享一次你必須與工作風格跟你差異很大的人合作的經驗。",
            "look_for": "適應力、換位思考、尋找共同點",
            "probes": [
                "你一開始嘗試什麼方式但行不通?",
                "這段關係後來如何演變?",
                "如果重來你會怎麼做?",
            ],
        },
    ],
    "adaptability": [
        {
            "q": "分享一次專案範圍或優先順序在進行中突然大幅改變的經驗,你如何因應?",
            "look_for": "情緒穩定、重新規劃、向利害關係人溝通變化",
            "probes": [
                "當下你的感受是什麼?",
                "你如何向團隊或利害關係人溝通這個變化?",
                "哪些東西你選擇放棄,哪些你堅持保留?",
            ],
        },
        {
            "q": "描述一次為了趕上時程,你必須快速學會一個新技能或技術的經驗。",
            "look_for": "學習策略、知識優先排序、懂得求助",
            "probes": [
                "你如何決定先學什麼?",
                "你向誰請教?",
                "哪些捷徑幫到你?哪些反而害你繞遠路?",
            ],
        },
    ],
    "ownership": [
        {
            "q": "請分享一次你接手了本來不屬於你職責範圍的問題的經驗,為什麼你選擇介入?",
            "look_for": "責任感、對介入時機的判斷、最終結果",
            "probes": [
                "你如何判斷這值得花你的時間?",
                "原本的負責人有什麼反應?",
                "如果再遇到類似情況,你還會介入嗎?",
            ],
        },
        {
            "q": "描述你職涯中最大的錯誤,以及你後來怎麼處理。",
            "look_for": "負責任、具體補救、反省學習、避免再犯的機制",
            "probes": [
                "你是什麼時候意識到這是個錯誤?",
                "你什麼時候告訴誰?",
                "這個經驗如何改變你後來的行為模式?",
            ],
        },
    ],
    "growth-mindset": [
        {
            "q": "請分享你收過最具挑戰性的一次回饋,你當時怎麼反應?",
            "look_for": "對批評的開放態度、具體的行為改變、後續跟進",
            "probes": [
                "你的第一反應是什麼?事後反思又是什麼?",
                "你具體改變了哪些行為?",
                "你怎麼確認自己真的進步了?",
            ],
        },
        {
            "q": "描述一個你察覺到自己有不足、而主動培養的技能,你是怎麼做的?",
            "look_for": "自我覺察、刻意練習、可測量的進步",
            "probes": [
                "你是如何發現這個不足的?",
                "你的學習計畫是什麼?",
                "你怎麼知道自己有進步?",
            ],
        },
    ],
    "conflict-resolution": [
        {
            "q": "分享一次你與同事或主管在專業上意見不合的經驗,後來如何收尾?",
            "look_for": "尊重但堅持立場、以證據論述、接受最終結果的成熟度",
            "probes": [
                "分歧的核心是什麼?",
                "你嘗試從哪些角度找共識?",
                "最後怎麼解決?你學到什麼?",
            ],
        },
    ],
    # === Engineering role-specific (台灣科技業最常使用) ===
    "technical-decision-making": [
        {
            "q": "請帶我走過一個你做過的重要技術決策,你權衡了哪些因素?",
            "look_for": "取捨分析、利害關係人意見、長期思考",
            "probes": [
                "你考慮過哪些其他方案?為什麼放棄它們?",
                "你如何驗證你的選擇是對的?",
                "如果今天重新決定,你會有什麼不同?",
            ],
        },
    ],
    "system-design": [
        {
            "q": "描述一個你設計過、後來必須大幅擴展或演進的系統。哪些地方你設計對了?哪些地方有遺憾?",
            "look_for": "對成長方向的理解、適當的抽象層次、務實取捨",
            "probes": [
                "哪些假設後來被驗證?哪些沒有?",
                "如果現在重新設計,你會怎麼做?",
                "你如何處理累積的技術債?",
            ],
        },
    ],
    "code-quality": [
        {
            "q": "分享一次你必須在「快速上線」與「維持程式碼品質」之間做選擇的經驗,你如何決定?",
            "look_for": "情境依賴的判斷、取捨的清楚溝通、後續收尾",
            "probes": [
                "你跟誰一起做這個決定?",
                "你有累積技術債嗎?你如何追蹤?",
                "最終結果如何?",
            ],
        },
    ],
    "debugging": [
        {
            "q": "請帶我走過你除過最難的一個 bug。你的除錯流程是什麼?",
            "look_for": "系統化的調查、假設測試、從失敗中學習",
            "probes": [
                "你最初的假設是什麼?為什麼錯了?",
                "哪些工具或技巧最有幫助?",
                "你後來如何避免類似的 bug?",
            ],
        },
    ],
    "technical-mentorship": [
        {
            "q": "分享一次你幫助隊友成長的經驗。你具體做了什麼?",
            "look_for": "針對個人需求調整方法、可測量的成長、耐心投入",
            "probes": [
                "你如何判斷對方需要什麼?",
                "哪些技巧有效?哪些無效?",
                "這段關係後來如何演變?",
            ],
        },
    ],
    # === Product role-specific ===
    "customer-empathy": [
        {
            "q": "分享一次你為某個使用者需求發聲、但這個需求並沒有反映在數據上的經驗。你如何說服別人?",
            "look_for": "質性洞察、用證據說故事、利害關係人的說服力",
            "probes": [
                "你是怎麼發現這個需求的?",
                "你遇到什麼阻力?",
                "結果如何?",
            ],
        },
    ],
    "prioritization": [
        {
            "q": "分享一次你必須對重要的利害關係人說「不」的經驗。你如何處理?",
            "look_for": "取捨的框架、透明溝通、維持關係",
            "probes": [
                "你用什麼標準來判斷?",
                "對方的反應如何?",
                "你給了什麼作為交換?",
            ],
        },
    ],
    "strategic-thinking": [
        {
            "q": "請帶我走過一個短期與長期目標相衝突的產品決策。你如何化解?",
            "look_for": "長期視野、願意做不受歡迎的選擇、追蹤結果",
            "probes": [
                "你如何對齊利害關係人?",
                "你接受了什麼短期的代價?",
                "這個長期賭注後來有回報嗎?",
            ],
        },
    ],
    "stakeholder-management": [
        {
            "q": "分享一次工程、業務、客戶成功三方都想要不同東西時,你如何處理的經驗。",
            "look_for": "談判、找到共同目標、透明的取捨",
            "probes": [
                "你如何把衝突攤開來談?",
                "各方分別放棄了什麼?",
                "這些團隊後來怎麼看你?",
            ],
        },
    ],
    "data-driven": [
        {
            "q": "描述一次數據與你的直覺相矛盾的經驗。你後來怎麼做?",
            "look_for": "誠實面對、同時檢查數據與直覺、更新信念",
            "probes": [
                "你如何驗證數據是對的?",
                "最後證實是哪一邊正確?",
                "這個經驗如何改變你後來做決策的方式?",
            ],
        },
    ],
    # === Finance role-specific ===
    "accuracy-under-pressure": [
        {
            "q": "請分享一次你在緊迫期限下完成帳務結算或財務分析的經驗。你如何確保數字的準確性?",
            "look_for": "結構化的檢查流程、知道哪些部分要複核、哪些可以信任、處理臨時修正",
            "probes": [
                "當時最容易出錯的風險是什麼?",
                "你怎麼在錯誤流出去之前攔截?",
                "有沒有哪次你漏掉某個細節?後來怎麼處理?",
            ],
        },
    ],
    "financial-judgment": [
        {
            "q": "描述一次你發現財務異常、但其他人都沒注意到的經驗。你如何調查與處理?",
            "look_for": "有證據支持的懷疑態度、重大性判斷、技巧性地向上呈報",
            "probes": [
                "是什麼讓你起疑?",
                "呈報之前你做了哪些驗證?",
                "利害關係人的反應如何?",
            ],
        },
    ],
    "business-partnership": [
        {
            "q": "請分享一次你用財務分析幫助非財務主管做出更好決策的經驗。最困難的部分是什麼?",
            "look_for": "把數字翻譯成商業敘事、尊重對方地挑戰假設、提供可行的建議",
            "probes": [
                "他們原本的計畫是什麼?",
                "你如何呈現這個取捨?",
                "他們後來有改變方向嗎?為什麼有或為什麼沒有?",
            ],
        },
    ],
    # === HR / People-specific ===
    "empathy-and-discretion": [
        {
            "q": "描述一次你必須處理敏感員工議題的情境。你如何在同理心與公司政策之間取得平衡?",
            "look_for": "主動傾聽、適當的保密處理、清楚但人性化的溝通",
            "probes": [
                "員工實際需要的是什麼?與他嘴上說的有沒有不同?",
                "你如何在保護他的隱私同時解決問題?",
                "從這次經驗你學到什麼處理類似情境的方法?",
            ],
        },
    ],
    "stakeholder-influence": [
        {
            "q": "請分享一次你成功說服用人主管或領導層改變做法的經驗 — 可能是招募決策、薪酬議題或人資政策。",
            "look_for": "同時運用數據與同理心、不在壓力下退讓、長期關係的維護",
            "probes": [
                "他們原本的立場是什麼?",
                "什麼證據或框架讓他們改變看法?",
                "後來你們的關係如何?",
            ],
        },
    ],
    "candidate-or-employee-advocacy": [
        {
            "q": "描述一次你必須為候選人或員工發聲、但他的需求與公司原本的方向衝突的經驗。你如何處理?",
            "look_for": "找到雙贏的框架、知道何時堅持、何時讓步、兩邊信任的維護",
            "probes": [
                "具體的衝突是什麼?",
                "你如何在內部提出這件事?",
                "你最後妥協了什麼以換到你想要的?",
            ],
        },
    ],
    # === Customer Success-specific ===
    "de-escalation": [
        {
            "q": "請分享你遇過最生氣的客戶。你如何把情況扭轉過來 — 或者如果扭轉不了,你學到了什麼?",
            "look_for": "在被攻擊時保持冷靜、把情緒與事實分開、具體的後續跟進",
            "probes": [
                "他真正的挫折是什麼?不只是他嘴上抱怨的內容",
                "你承諾了什麼?你有做到嗎?",
                "如果重來一次你會怎麼做?",
            ],
        },
    ],
    "customer-advocacy": [
        {
            "q": "描述一次你根據客戶回饋推動產品或工程團隊改變的經驗。結果如何?",
            "look_for": "把回饋整合成清楚的請求、在內部的信用、可衡量的結果",
            "probes": [
                "你是聽到幾位客戶反映後才決定向上呈報?",
                "工程/產品團隊一開始的反應如何?",
                "最後上線了什麼?對那些客戶真的有幫助嗎?",
            ],
        },
    ],
    "retention-mindset": [
        {
            "q": "請分享一次你留住了一個快要流失的客戶的經驗。當時有哪些警訊?你如何介入?",
            "look_for": "對早期警訊的敏感度、結構化的介入、長期信任的建立",
            "probes": [
                "最早的徵兆是什麼?",
                "你嘗試了什麼?哪些有效?",
                "這個客戶現在還在嗎?是什麼讓這段關係持續下去?",
            ],
        },
    ],
    # === Leadership-specific (manager/director/vp 層級會被注入) ===
    "team-building": [
        {
            "q": "請分享你帶過或打造過最好的一個團隊。是什麼讓這個團隊有效?",
            "look_for": "有意識的招募、互補的技能組合、心理安全感、具體成果",
            "probes": [
                "你的招募哲學是什麼?",
                "你如何處理表現不佳的成員?",
                "如果重來一次你會有什麼不同?",
            ],
        },
    ],
    "strategic-vision": [
        {
            "q": "描述一個你為團隊或組織設定的願景。你如何形成這個願景、又如何溝通出去?",
            "look_for": "立基於現實脈絡、有感召力但務實、能翻譯成行動",
            "probes": [
                "在全面投入前,你如何驗證這個願景?",
                "你遇到哪些阻力?",
                "你如何衡量朝這個願景的進展?",
            ],
        },
    ],
    "performance-management": [
        {
            "q": "請分享一次你管理表現不佳的成員的經驗。你做了什麼?",
            "look_for": "早期介入、清楚的期望、公平性、有行動的決心",
            "probes": [
                "你最早什麼時候察覺到?",
                "在向上呈報之前你試過什麼?",
                "最後結果如何?",
            ],
        },
    ],
    "change-management": [
        {
            "q": "請帶我走過一個你帶領過的重大組織變革。最困難的部分是什麼?",
            "look_for": "利害關係人梳理、溝通節奏、處理阻力",
            "probes": [
                "誰是最抗拒的?為什麼?",
                "哪些部分是你低估的?",
                "如果重來你會怎麼做?",
            ],
        },
    ],
    # === Design-specific ===
    "design-thinking": [
        {
            "q": "請帶我走過你最近一個專案的設計流程,從問題定義到最終解決方案。",
            "look_for": "以使用者為中心、發散式探索、有依據地收斂",
            "probes": [
                "你如何定義這個問題?",
                "你捨棄了哪些想法?為什麼?",
                "你如何驗證最後的解決方案?",
            ],
        },
    ],
    "user-research": [
        {
            "q": "請分享一次使用者研究的洞察大幅改變了你設計方向的經驗。",
            "look_for": "願意承認自己原本想錯、研究成果的綜合、可執行的轉譯",
            "probes": [
                "你原本預期會發現什麼?",
                "你如何說服利害關係人轉向?",
                "如果重來你會怎麼設計這個研究?",
            ],
        },
    ],
    "visual-communication": [
        {
            "q": "描述一次你必須向抱持懷疑的利害關係人呈現設計理念的經驗。",
            "look_for": "清楚的敘事、立基於使用者需求、處理質疑",
            "probes": [
                "當時有哪些質疑?",
                "你當下如何回應?",
                "下次準備時你會有什麼不同?",
            ],
        },
    ],
    # === Sales-specific ===
    "relationship-building": [
        {
            "q": "描述一段你建立的長期客戶關係。你如何經營這段關係?",
            "look_for": "真誠的投入、持續提供價值、處理關係中的變化",
            "probes": [
                "你最一開始如何建立信任?",
                "有哪些挑戰考驗過這段關係?",
                "它隨時間如何演變?",
            ],
        },
    ],
    "negotiation": [
        {
            "q": "請分享一次困難的談判中你找到雙贏結果的經驗。你是怎麼做到的?",
            "look_for": "理解對方的利益、創意、耐心",
            "probes": [
                "一開始卡住的點是什麼?",
                "你學到對方的哪些優先順序?",
                "什麼取捨讓這個案子談成?",
            ],
        },
    ],
    # === Operations-specific ===
    "process-optimization": [
        {
            "q": "描述一個你顯著改善過的流程。你如何找出問題並實施改變?",
            "look_for": "根本原因分析、可衡量的改善、變革管理、持續的影響",
            "probes": [
                "你如何量化改善的幅度?",
                "你遇到什麼阻力?",
                "這個改善有持續維持下去嗎?",
            ],
        },
    ],
    "cross-functional-coordination": [
        {
            "q": "請分享一次你需要協調多個優先順序衝突的團隊的經驗。你如何讓事情繼續推進?",
            "look_for": "利害關係人盤點、清楚的溝通節奏、升級判斷、沒有正式權力時的 ownership",
            "probes": [
                "關鍵的利害關係人是誰?他們各自最在乎什麼?",
                "優先順序真正衝突的點在哪?你如何促成一個決定?",
                "如果重來一次,你會怎麼更早取得共識?",
            ],
        },
    ],
    "risk-management": [
        {
            "q": "描述一次你在問題變成事故前,就辨識出重大營運風險的經驗。你採取了什麼行動?",
            "look_for": "主動發現、結構化評估機率與衝擊、具體的緩解措施、清楚地向主管溝通",
            "probes": [
                "你是在例行檢視中還是在不尋常的地方第一次察覺這個風險?",
                "你如何決定哪些要立即緩解、哪些要接受、哪些要升級?",
                "最後的結果是什麼?這個經驗如何改變你之後的監控方式?",
            ],
        },
    ],
    "execution-rigor": [
        {
            "q": "請分享一個你準時依範圍交付的複雜專案。讓它成功的關鍵是什麼?",
            "look_for": "規劃、風險管理、溝通、從挫折中復原",
            "probes": [
                "什麼事情差點讓它出軌?",
                "你如何讓利害關係人持續掌握進度?",
                "有什麼你會改進的地方?",
            ],
        },
    ],
    # === Marketing-specific ===
    "creative-strategy": [
        {
            "q": "請分享一次你開發出真的打中受眾的行銷活動。這個點子是怎麼來的?",
            "look_for": "對受眾的洞察、創意的原創性、扣緊商業目的",
            "probes": [
                "是什麼讓你有信心這個會成功?",
                "你如何衡量成功?",
                "如果重來你會有什麼不同?",
            ],
        },
    ],
    "analytical-thinking": [
        {
            "q": "描述一個表現不如預期的行銷活動。你從數據中學到了什麼?",
            "look_for": "誠實的診斷、分辨訊號與雜訊、把學到的套用到下一次",
            "probes": [
                "你檢視了哪些數據?",
                "根本原因是什麼?",
                "這個經驗如何改變你下一個活動的做法?",
            ],
        },
    ],
    # === Research-specific ===
    "scientific-rigor": [
        {
            "q": "請分享一次你得到一個「好到不像真的」結果的經驗。你如何做壓力測試?",
            "look_for": "對正向結果的懷疑、明確的 null hypothesis 思考、願意推翻自己的結論",
            "probes": [
                "最可能讓這是一個 artifact 的原因有哪些?",
                "你在發表或回報之前做了哪些 sanity check?",
                "你有沒有因為這個原因決定不發表某個結果?",
            ],
        },
    ],
    "research-communication": [
        {
            "q": "請分享一次你必須向非常不同的對象解釋你的研究 — 像是高層、臨床人員、記者或贊助單位。你如何調整?",
            "look_for": "對聽眾的理解、去除術語但不失真、接受必要的簡化",
            "probes": [
                "你砍掉了什麼?保留了什麼?",
                "最難翻譯的概念是什麼?",
                "你怎麼確認對方真的理解了?",
            ],
        },
    ],
    "long-horizon-thinking": [
        {
            "q": "描述一個你持續投入超過兩年的研究問題。低潮期是什麼讓你繼續保持專注?",
            "look_for": "內在動機、對模糊的容忍度、分得清 pivot 與放棄的差別",
            "probes": [
                "你最懷疑要不要繼續的是什麼時候?",
                "你用什麼里程碑判斷自己還在前進?",
                "如果明天必須放棄,你最不甘心沒做的是什麼?",
            ],
        },
    ],
    # === Legal-specific ===
    "legal-reasoning": [
        {
            "q": "請帶我走過一個答案並不明顯的複雜法律議題。你如何處理?",
            "look_for": "結構化分析、權衡法條/判例/實務效應、對不確定性誠實",
            "probes": [
                "你不同意的那一方最強的論點是什麼?",
                "你最後的結論是什麼?信心有多高?",
                "什麼情況會改變你的分析?",
            ],
        },
    ],
    "risk-assessment": [
        {
            "q": "請分享一次你必須在重大法律風險與商業機會之間做取捨的經驗。你如何處理?",
            "look_for": "量化風險暴露、理解商業脈絡、給出明確建議而非模稜兩可",
            "probes": [
                "最壞與最好的結果分別是什麼?",
                "你如何向業務端溝通不確定性?",
                "如果再遇到一次類似情境,你會做什麼不同的事?",
            ],
        },
    ],
    "client-counseling": [
        {
            "q": "描述一次你必須向商業客戶(內部或外部)傳達對方不想聽的建議的經驗。你如何表達?",
            "look_for": "同理商業目標、清楚呈現風險、提供具體替代方案而非只說不",
            "probes": [
                "你如何準備這次溝通?",
                "你提供了哪些替代方案?",
                "後來你們的關係如何?",
            ],
        },
    ],
    # === Healthcare-specific ===
    "patient-safety": [
        {
            "q": "請分享一次你為病人安全議題發聲的經驗 — 即使那代表要質疑資深同事或既有流程。",
            "look_for": "願意跨越階層向上呈報、對錯誤的系統性思考、後續追蹤",
            "probes": [
                "是什麼讓你注意到這個問題?",
                "你如何提出?告訴了誰?",
                "結果有什麼改變?",
            ],
        },
    ],
    "clinical-judgment": [
        {
            "q": "描述一個你面對重大診斷或治療不確定性的個案。你如何決定下一步?",
            "look_for": "系統化地收集資訊、知道何時向上呈報或會診、避免過早下結論",
            "probes": [
                "你當時權衡的前 2-3 個可能性是什麼?",
                "你向誰諮詢?什麼時候?",
                "這個個案最後如何收尾?",
            ],
        },
    ],
    "empathy-under-pressure": [
        {
            "q": "請分享一次你照顧處於極度情緒困境的病人或家屬的經驗。你如何同時管理自己的反應又保持在位陪伴?",
            "look_for": "真誠的同在、能保護自己永續工作的界線、在需要時尋求支持",
            "probes": [
                "對你個人來說最難的是什麼?",
                "事後你如何消化這個情境?",
                "相同情境再發生,你會做一樣或不一樣的事?",
            ],
        },
    ],
}


# ---------------------------------------------------------------------------
# Extra templates: gap fills for competencies that had no template, plus Q2
# variants for competencies that previously had only Q1. Loaded from a sibling
# data file so the main dicts above stay readable.
# ---------------------------------------------------------------------------
def _load_extra_templates() -> None:
    """Merge Q2 variants and gap-fill questions from _templates_extra.py.

    Safe no-op if the data file is missing — the main dicts above still
    produce a working question bank.
    """
    import importlib.util

    extras_path = Path(__file__).parent / "_templates_extra.py"
    if not extras_path.is_file():
        return
    spec = importlib.util.spec_from_file_location("_templates_extra", extras_path)
    if spec is None or spec.loader is None:
        return
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for key, entries in getattr(module, "EXTRA_EN", {}).items():
        QUESTION_TEMPLATES.setdefault(key, []).extend(entries)
    for key, entries in getattr(module, "EXTRA_ZH", {}).items():
        QUESTION_TEMPLATES_ZH_TW.setdefault(key, []).extend(entries)


_load_extra_templates()


# Traditional Chinese descriptions for role-specific competencies
# (Only the ones with templates — keep in sync with QUESTION_TEMPLATES_ZH_TW.)
ROLE_COMPETENCIES_ZH_TW = {
    "technical-decision-making": "評估取捨,選擇適當的解決方案",
    "system-design": "設計可擴展、可維護的系統",
    "code-quality": "撰寫乾淨、有測試、易審閱的程式碼",
    "debugging": "在壓力下系統化地排除問題",
    "technical-mentorship": "透過 code review 與 pairing 提升隊友能力",
    "customer-empathy": "深入理解使用者需求",
    "prioritization": "做出有數據依據的取捨決策",
    "strategic-thinking": "將決策連結到商業成果",
    "stakeholder-management": "平衡各方利益",
    "data-driven": "用指標驗證假設",
    # Finance
    "accuracy-under-pressure": "在緊迫期限下交付精確的數字",
    "financial-judgment": "察覺異常、評估重大性、管理風險",
    "business-partnership": "把財務翻譯成商業上可行的建議",
    # HR / People
    "empathy-and-discretion": "以同理心與保密原則處理敏感情境",
    "candidate-or-employee-advocacy": "在個人需求與公司利益間取得平衡",
    "stakeholder-influence": "在無正式權威下影響用人主管、領導層與員工",
    # Customer Success
    "customer-advocacy": "在公司內部為客戶需求發聲",
    "de-escalation": "把生氣的客戶轉變成信任的夥伴",
    "retention-mindset": "著眼於長期價值而非單次交易",
    # Leadership
    "team-building": "招募與培養人才",
    "strategic-vision": "設定長期方向",
    "performance-management": "輔導與問責",
    "change-management": "帶領組織轉型",
    # Design
    "design-thinking": "應用以人為本的設計流程",
    "user-research": "把研究洞察轉譯成設計決策",
    "visual-communication": "向非設計背景的對象呈現設計理由",
    "design-systems": "建構可規模化的設計系統",
    "iteration": "快速吸收回饋並迭代設計",
    # Sales
    "relationship-building": "與潛在客戶建立信任",
    "negotiation": "找到雙方受益的結果",
    "pipeline-management": "預測成交節奏與漏斗",
    "objection-handling": "用證據回應客戶疑慮",
    "customer-success": "確保客戶的長期價值",
    # Operations
    "process-optimization": "消除低效流程",
    "execution-rigor": "準時交付複雜專案",
    "cross-functional-coordination": "跨團隊協調與推動工作",
    "risk-management": "預判並管理營運風險",
    "systems-thinking": "看見連鎖效應與二階影響",
    # Marketing
    "creative-strategy": "開發有感召力的敘事",
    "analytical-thinking": "衡量並優化活動成效",
    "audience-understanding": "做出有根據的受眾分眾與定位",
    "cross-channel-execution": "跨通路協調一致的執行",
    "brand-stewardship": "維護品牌的長期資產價值",
    # Finance (extended)
    "compliance-mindset": "遵循控制機制但不失務實判斷",
    "analytical-rigor": "建立能承受檢驗的分析",
    # HR / People (extended)
    "process-design": "設計可規模化但不官僚的人事流程",
    "data-informed-people-decisions": "用人事數據支持判斷而不過度依賴指標",
    # Customer Success (extended)
    "proactive-outreach": "在客戶提出前預判並聯繫",
    "cross-team-translation": "在客戶語言與產品/工程語言之間搭橋",
    # Research
    "scientific-rigor": "假設驅動的研究、實證驗證、智識誠實",
    "research-communication": "發表、簡報、針對不同對象翻譯研究成果",
    "long-horizon-thinking": "在多年開放問題上維持專注與判斷力",
    "interdisciplinary-collaboration": "跨領域合作、尊重不同學門的規範",
    "experimental-design": "設計能真正回答問題的研究",
    # Legal
    "legal-reasoning": "基於法條、判例與實務效應建構嚴謹論點",
    "risk-assessment": "權衡法律風險與商業影響、重大性",
    "client-counseling": "把法律分析翻譯成可執行的商業建議",
    "regulatory-navigation": "掌握變動法規並務實運用",
    "ethical-judgment": "辨識並處理利益衝突與職業責任",
    # Healthcare
    "patient-safety": "系統化地預防錯誤、遇到疑慮時敢於發聲",
    "clinical-judgment": "在診斷不確定下做決策、知道何時向上呈報",
    "empathy-under-pressure": "在高壓情境下仍能提供富同理心的照護",
    "interdisciplinary-teamwork": "與醫師、護理師、藥師、專科無礙協作",
    "compliance-and-documentation": "謹慎記錄、遵守流程、具備法規意識",
    # Leadership (extended)
    "organizational-design": "為影響力而設計團隊結構",
}

# Traditional Chinese competency descriptions (universal only)
UNIVERSAL_COMPETENCIES_ZH_TW = {
    "communication": "清楚表達想法、主動聆聽、依對象調整溝通風格",
    "problem-solving": "有系統地拆解模糊或複雜的問題",
    "collaboration": "跨團隊與跨職能的有效合作",
    "adaptability": "面對變化與不確定時保持彈性",
    "ownership": "主動超越職責範圍承擔責任",
    "growth-mindset": "尋求回饋、從錯誤中學習",
    "conflict-resolution": "以建設性方式處理分歧",
}

# Structural labels used in the markdown output, keyed by language
LABELS = {
    "en": {
        "title": "Behavioral Interview Question Bank",
        "candidate_info": "Candidate Information",
        "target_role": "Target Role",
        "role_category": "Role Category",
        "seniority_level": "Seniority Level",
        "industry": "Industry",
        "generated_date": "Generated Date",
        "selected_competencies": "Selected Competencies",
        "competency": "Competency",
        "category": "Category",
        "priority": "Priority",
        "universal": "Universal",
        "specific_suffix": "-specific",
        "critical": "Critical",
        "important": "Important",
        "competency_heading": "Competency",
        "purpose": "Purpose",
        "look_for": "Look For",
        "probes": "Follow-Up Probes",
        "scoring_anchors": "Scoring Anchors",
        "anchor_5": "5: Rich STAR with quantified impact and clear personal ownership",
        "anchor_3": "3: Complete STAR but lacking specificity or depth",
        "anchor_1": "1: Hypothetical, team-only language, or no relevant example",
        "flow_heading": "Interview Flow Recommendations",
        "flow_warmup": "**Warm-up** (5 min): Start with a universal competency question — communication or collaboration",
        "flow_core": "**Core competencies** (30-40 min): Cover questions in priority order",
        "flow_deep": "**Deep dive** (10-15 min): Spend extra time on the most critical competency",
        "flow_candidate_q": "**Candidate questions** (5-10 min): Reserve time for candidate's questions",
        "notes_heading": "Notes for Interviewer",
        "note_probes": "Use follow-up probes liberally — they reveal more than prepared answers",
        "note_specifics": "Take notes on specific examples, not just impressions",
        "note_quotes": "Record verbatim quotes when possible for report accuracy",
        "note_star": "Watch for STAR completeness: Situation, Task, Action, Result",
        "fallback_note": "",
    },
    "zh-TW": {
        "title": "行為面試題庫",
        "candidate_info": "候選人資訊",
        "target_role": "目標職位",
        "role_category": "角色類別",
        "seniority_level": "資深程度",
        "industry": "產業",
        "generated_date": "產生日期",
        "selected_competencies": "選定職能",
        "competency": "職能",
        "category": "類別",
        "priority": "優先度",
        "universal": "通用",
        "specific_suffix": "-專屬",
        "critical": "關鍵",
        "important": "重要",
        "competency_heading": "職能",
        "purpose": "目的",
        "look_for": "觀察重點",
        "probes": "後續追問",
        "scoring_anchors": "評分錨點",
        "anchor_5": "5 分：完整 STAR 並含量化影響與清楚的個人貢獻",
        "anchor_3": "3 分：STAR 完整但深度或具體性不足",
        "anchor_1": "1 分：假設性、團隊式語言、或無相關實例",
        "flow_heading": "面試流程建議",
        "flow_warmup": "**熱身** (5 分鐘)：從通用職能問題開始,如溝通或協作",
        "flow_core": "**核心職能** (30-40 分鐘)：依優先順序涵蓋所有問題",
        "flow_deep": "**深度挖掘** (10-15 分鐘)：在最關鍵的職能上多花時間",
        "flow_candidate_q": "**候選人提問** (5-10 分鐘)：保留時間讓候選人提問",
        "notes_heading": "面試官筆記",
        "note_probes": "大量使用後續追問 — 追問比準備好的答案更能揭露真實行為",
        "note_specifics": "記錄具體案例,不要只記印象",
        "note_quotes": "盡可能保留候選人的原話,對後續報告寫作有幫助",
        "note_star": "注意 STAR 完整度：情境 Situation、任務 Task、行動 Action、結果 Result",
        "fallback_note": "> 備註:此職能目前僅提供英文題目模板。進階職能題目請參考 references/question-library.md",
    },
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


def detect_seniority(title: str, explicit: str | None = None,
                     category: str | None = None) -> str:
    """Detect seniority level from title or explicit argument.

    Uses word-boundary matching so "ux designer" doesn't match the "i"
    token for junior, and "iii" only matches as a standalone word.

    category, if provided, allows context-aware overrides:
    - **healthcare**: "staff" is intentionally skipped because "Staff Nurse"
      / "Staff Physician" / "Staff Pharmacist" are base-clinical titles, not
      the tech industry's senior-IC "Staff" seniority level.
    - **research + professor**: academic faculty titles use "associate" and
      "assistant" as compound modifiers (Associate Professor = mid-career
      tenured, Assistant Professor = early-career tenure-track), NOT as
      junior-level markers like "Associate Engineer". Detect compounds
      directly instead of falling through to bare "associate" → junior.
    """
    if explicit:
        return explicit.lower()
    title_lower = title.lower()

    # Academic faculty compounds — detect BEFORE normal keyword loop so
    # "associate professor" doesn't get captured by the junior "associate"
    # keyword. All three are tenure-track / tenured faculty; map to the
    # closest universal level: assistant → mid, associate → senior,
    # full/bare professor → staff.
    if category == "research" and ("professor" in title_lower or "教授" in title_lower):
        if "assistant professor" in title_lower or "助理教授" in title_lower:
            return "mid"
        if "associate professor" in title_lower or "副教授" in title_lower:
            return "senior"
        # "Full Professor", "Tenured Professor", or bare "Professor"/"教授"
        return "staff"

    levels = ["vp", "director", "manager", "staff", "senior", "junior", "mid"]
    if category == "healthcare":
        levels = [l for l in levels if l != "staff"]
    for level in levels:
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
                           competencies: list[str], lang: str = "en") -> str:
    """Generate the markdown question bank in the requested language.

    lang: "en" (default) or "zh-TW". For zh-TW, universal competencies use
    translated templates and all labels are in Traditional Chinese. Role-
    specific competencies fall back to English with a footnote.
    """
    from datetime import date
    today = date.today().isoformat()

    L = LABELS.get(lang, LABELS["en"])
    templates_zh = QUESTION_TEMPLATES_ZH_TW if lang == "zh-TW" else {}
    universal_desc_zh = UNIVERSAL_COMPETENCIES_ZH_TW if lang == "zh-TW" else {}
    role_desc_zh = ROLE_COMPETENCIES_ZH_TW if lang == "zh-TW" else {}

    out = []
    out.append(f"# {L['title']}\n")
    out.append(f"## {L['candidate_info']}")
    out.append(f"- **{L['target_role']}**: {title}")
    out.append(f"- **{L['role_category']}**: {category}")
    out.append(f"- **{L['seniority_level']}**: {level}")
    out.append(f"- **{L['industry']}**: {industry}")
    out.append(f"- **{L['generated_date']}**: {today}")
    out.append("")
    out.append(f"## {L['selected_competencies']}")
    out.append(f"| # | {L['competency']} | {L['category']} | {L['priority']} |")
    out.append("|---|---|---|---|")

    for i, comp in enumerate(competencies, 1):
        if comp in UNIVERSAL_COMPETENCIES:
            cat = L["universal"]
        elif category != "leadership" and comp in ROLE_COMPETENCIES.get("leadership", {}):
            # Leadership competency injected into a functional category
            # (happens at manager/director/vp level). Label it honestly.
            cat = f"Leadership{L['specific_suffix']}"
        else:
            cat = f"{category.title()}{L['specific_suffix']}"
        priority = L["critical"] if i <= 3 else L["important"]
        out.append(f"| {i} | {comp} | {cat} | {priority} |")
    out.append("")

    # Generate questions per competency
    q_num = 1
    for comp in competencies:
        out.append(f"---\n")
        out.append(f"## {L['competency_heading']}: {comp}")

        # Description — prefer localized if available
        desc = universal_desc_zh.get(comp) or \
               role_desc_zh.get(comp) or \
               UNIVERSAL_COMPETENCIES.get(comp) or \
               ROLE_COMPETENCIES.get(category, {}).get(comp) or \
               ROLE_COMPETENCIES.get("leadership", {}).get(comp, "")
        out.append(f"*{desc}*\n")

        # Pick templates: zh-TW universal → role-specific falls back to English
        templates = templates_zh.get(comp) or QUESTION_TEMPLATES.get(comp, [])
        using_fallback = (lang == "zh-TW" and comp not in templates_zh and templates)
        if using_fallback and L.get("fallback_note"):
            out.append(L["fallback_note"])
            out.append("")

        # Prefix for "Purpose: ..." — "Evaluate" in English, "評估" in zh-TW
        purpose_prefix = "評估 " if lang == "zh-TW" else "Evaluate "

        if not templates:
            # Fallback generic question if no template exists at all
            out.append(f"### Q{q_num}: Tell me about a time you demonstrated {comp} in a meaningful way.")
            out.append(f"**{L['purpose']}**: {purpose_prefix}{comp}")
            out.append(f"**{L['look_for']}**: Specific behavior, clear individual contribution, measurable outcome")
            out.append("")
            out.append(f"**{L['probes']}**:")
            out.append("1. What made this situation challenging?")
            out.append("2. What alternatives did you consider?")
            out.append("3. What did you learn?")
            out.append("")
            out.append(f"**{L['scoring_anchors']}**:")
            out.append(f"- {L['anchor_5']}")
            out.append(f"- {L['anchor_3']}")
            out.append(f"- {L['anchor_1']}")
            out.append("")
            q_num += 1
            continue

        for tpl in templates:
            out.append(f"### Q{q_num}: {tpl['q']}")
            out.append(f"**{L['purpose']}**: {purpose_prefix}{comp}")
            out.append(f"**{L['look_for']}**: {tpl['look_for']}")
            out.append("")
            out.append(f"**{L['probes']}**:")
            for j, probe in enumerate(tpl["probes"], 1):
                out.append(f"{j}. {probe}")
            out.append("")
            out.append(f"**{L['scoring_anchors']}**:")
            out.append(f"- {L['anchor_5']}")
            out.append(f"- {L['anchor_3']}")
            out.append(f"- {L['anchor_1']}")
            out.append("")
            q_num += 1

    out.append("---\n")
    out.append(f"## {L['flow_heading']}")
    out.append(f"- {L['flow_warmup']}")
    out.append(f"- {L['flow_core']}")
    out.append(f"- {L['flow_deep']}")
    out.append(f"- {L['flow_candidate_q']}")
    out.append("")
    out.append(f"## {L['notes_heading']}")
    out.append(f"- {L['note_probes']}")
    out.append(f"- {L['note_specifics']}")
    out.append(f"- {L['note_quotes']}")
    out.append(f"- {L['note_star']}")

    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(
        description="Generate a behavioral interview question bank",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  # Generate a question bank from a plain title
  %(prog)s --title "Senior Software Engineer" --level senior --industry tech

  # Generate from a LinkedIn job-posting URL (slug parsed automatically)
  %(prog)s --linkedin-url "https://www.linkedin.com/jobs/view/senior-software-engineer-at-google-1234567890"

  # Preview what the URL parses to without generating questions
  %(prog)s --linkedin-url "<url>" --parse-url-only

  # Generate in Traditional Chinese (台灣 HR 使用者首選)
  %(prog)s --title "Staff Backend Engineer" --lang zh-TW

  # Write the output to a file instead of stdout
  %(prog)s --title "Product Manager" --output question-bank.md

  # Structured JSON output (pipe to jq, etc.)
  %(prog)s --title "UX Designer" --json

  # Explore what's available
  %(prog)s --list-roles
  %(prog)s --list-competencies

Tip: seniority level and role category are auto-detected from the title.
Use --level to override, e.g. "Senior Accountant" is detected as finance/senior,
but you can force --level mid if the candidate has less experience than the title suggests.
""",
    )
    parser.add_argument("--title", help="Job title (e.g., 'Senior Software Engineer')")
    parser.add_argument("--linkedin-url", help="LinkedIn job-posting or profile URL; the script parses "
                                                "the URL structure only and never fetches the page.")
    parser.add_argument(
        "--level",
        choices=["junior", "mid", "senior", "staff", "manager", "director", "vp"],
        help="Seniority level. If omitted, it's auto-detected from the title.",
    )
    parser.add_argument(
        "--industry",
        default="general",
        help="Industry context hint (default: general). Display-only label "
             "that appears in the question bank header — it does NOT affect "
             "which questions or competencies are selected. The interviewer "
             "and calling agent can use this field to mentally adapt "
             "questions for industry-specific concerns (e.g. regulatory "
             "focus for fintech, patient safety for healthcare).",
    )
    parser.add_argument("--lang", choices=["en", "zh-TW"], default="en",
                        help="Output language (default: en). 'zh-TW' uses Traditional "
                             "Chinese for all labels and for universal-competency question "
                             "templates. Role-specific templates fall back to English with "
                             "a footnote.")
    parser.add_argument("--output", "-o", help="Output file path (default: stdout)")
    parser.add_argument("--json", action="store_true", help="Output as JSON instead of Markdown")
    parser.add_argument("--list-roles", action="store_true", help="List available role categories")
    parser.add_argument("--list-competencies", action="store_true", help="List all competencies")
    parser.add_argument("--parse-url-only", action="store_true",
                        help="Parse --linkedin-url and print the extracted fields as JSON, then exit.")

    args = parser.parse_args()

    if args.list_roles:
        if args.json:
            # Structured output for programmatic enumeration — agents can
            # use this to discover available categories without scraping
            # the human-readable text form.
            print(json.dumps({
                "categories": [
                    {"name": cat, "sample_keywords": ROLE_KEYWORDS[cat][:5]}
                    for cat in ROLE_KEYWORDS
                ],
            }, indent=2, ensure_ascii=False))
        else:
            print("Available role categories:", file=sys.stderr)
            for cat in ROLE_KEYWORDS:
                print(f"  - {cat}: {', '.join(ROLE_KEYWORDS[cat][:3])}...", file=sys.stderr)
        return 0

    if args.list_competencies:
        if args.json:
            print(json.dumps({
                "universal": [
                    {"name": comp, "description": desc}
                    for comp, desc in UNIVERSAL_COMPETENCIES.items()
                ],
                "role_specific": {
                    cat: [
                        {"name": comp, "description": desc}
                        for comp, desc in comps.items()
                    ]
                    for cat, comps in ROLE_COMPETENCIES.items()
                },
            }, indent=2, ensure_ascii=False))
        else:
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

    # Treat whitespace-only title as empty. Otherwise "   " would pass the
    # "if not args.title" check below and produce an empty-role question bank.
    if args.title is not None and not args.title.strip():
        args.title = None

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
    level = detect_seniority(args.title, args.level, category=category)
    competencies = select_competencies(category, level)

    if args.json:
        output = json.dumps({
            "title": args.title,
            "category": category,
            "level": level,
            "industry": args.industry,
            "lang": args.lang,
            "competencies": competencies,
            "questions": [
                {
                    "competency": comp,
                    # Respect --lang: fall back to English templates for
                    # competencies without a zh-TW translation so consumers
                    # always get SOMETHING, with the fallback made visible
                    # via the "language" field on each template set.
                    "templates": (
                        QUESTION_TEMPLATES_ZH_TW.get(comp)
                        if (args.lang == "zh-TW" and comp in QUESTION_TEMPLATES_ZH_TW)
                        else QUESTION_TEMPLATES.get(comp, [])
                    ),
                    "template_language": (
                        "zh-TW"
                        if (args.lang == "zh-TW" and comp in QUESTION_TEMPLATES_ZH_TW)
                        else "en"
                    ),
                }
                for comp in competencies
            ],
        }, indent=2, ensure_ascii=False)
    else:
        output = generate_question_bank(args.title, level, args.industry, category, competencies, args.lang)

    if args.output:
        try:
            Path(args.output).write_text(output, encoding="utf-8")
        except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
            print(f"Error writing --output {args.output}: {e}", file=sys.stderr)
            return 1
        print(f"Question bank written to {args.output}", file=sys.stderr)
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
