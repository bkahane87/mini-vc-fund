"""All settings in one place: which model does which job, spending limits, scoring rules.

Model strings are "<provider>:<model id>". Provider is "gemini" (Google AI Studio, direct)
or "openrouter". Model IDs are copied exactly from Google's model list and
openrouter.ai/api/v1/models (checked 2026-12-04).
"""

# Job name -> (first choice, backup)
MODELS: dict[str, tuple[str, str]] = {
    # Scope check: simple yes/no on a homepage, high volume. Cheapest Gemini on the free tier.
    # Backup: one pinned free open source model.
    # (google/gemma-4-31b-it:free was the first pick but returned 429 "provider busy" on 2026-12-04.)
    "spotter": ("gemini:gemini-3.5-flash-lite", "openrouter:nvidia/nemotron-3.5-lightning:free"),
    # Hunters: decide their own searches, five missions a day. Free Flash-Lite until we know
    # Ben's per-account limit for gemini-3.8-flash.
    "hunter": ("gemini:gemini-3.5-flash-lite", "openrouter:nvidia/nemotron-3.5-lightning:free"),
    # Multi-step web research with tools, the highest volume paid job. Haiku is 20x cheaper than Sonnet;
    # the test set (phase 2) checks whether its research is good enough. Backup: newest Gemini Flash.
    "researcher": ("openrouter:anthropic/claude-haiku-5.5", "gemini:gemini-3.8-flash"),
    # Checks findings against Ben's rubric and explains: quality matters. Same backup.
    "judge": ("openrouter:anthropic/claude-sonnet-5.5", "gemini:gemini-3.8-flash"),
}

# Spending
MONTHLY_CAP_USD = 10.0  # past this, paid (Claude) jobs switch to their backup for the rest of the month
EXA_DAILY_SEARCH_CAP = 60  # Exa searches a day across hunters and researcher, counted in the database

# How much work one daily run does
MAX_SCOPE_CHECKS_PER_RUN = 40  # new companies checked a day; the rest wait for tomorrow (day-one YC flood)
SPOTTER_CALL_PAUSE_SECONDS = 4  # pause between free-model calls to stay under per-minute limits
MAX_RESEARCH_PER_RUN = 10  # most companies the researcher looks at per daily run
MAX_RESEARCH_PER_SOURCE = 4  # no single source fills the research slots
HUNTER_MAX_SEARCHES = 5  # Exa searches per hunter mission a day; 5 missions = 25
HUNTER_MAX_TURNS = 8  # model turns per hunter mission before it must stop
RESEARCHER_MAX_TOOL_CALLS = 8  # tool calls per company (page reads and job boards are free)
RESEARCHER_MAX_SEARCHES = 3  # of those, Exa searches per company

# Target (docs/sourcing.md)
COUNTRIES = ("US", "IL")
MAX_TOTAL_RAISED_USD = 5_000_000  # total raised at most $5M
MAX_COMPANY_AGE_YEARS = 3  # founded within the last 3 years
JUST_RAISED_WINDOW_DAYS = 365  # a first check this recent still counts as timing
YC_BATCHES: list[str] = []  # filled in Task 6 after checking yc-oss batch names

# Signals: how strong a timing or quality signal is, and how fast it fades
STRENGTH_POINTS = {"strong": 3.0, "medium": 2.0, "weak": 1.0}
HALF_LIFE_DAYS = 30  # a signal loses half its weight every 30 days
WATCHLIST_EXPIRY_DAYS = 90  # single signal companies drop off after 90 days with nothing new

# Quality: points for each fact-checked "yes"; red flags subtract
QUALITY_POINTS = {
    "founder_market_fit": 2,  # worked inside the problem they solve
    "built_before": 2,  # prior startup, early at a breakout company, shipped a product people used
    "technical_founder": 1,
    "team_of_two": 1,  # full-time team of 2 or more
    "named_backers": 2,  # named pre-seed funds or active angels
    "selective_accelerator": 2,
    "product_live": 1,
    "real_users": 1,  # reviews, community, pilots
    "paying_customers": 2,
    "revenue": 2,
    "hiring": 1,  # founding roles open on a public job board
    "thesis_fit": 2,  # decided by the judge against theses.md
    "red_no_product": -3,  # no product 12+ months after founding
    "red_vague_claims": -3,
    "red_services": -3,  # services revenue presented as product revenue
    "red_token_sale": -3,
}
# Outside proof the company is real. Hot needs at least one of these to be "yes".
LEGIT_CHECKS = ("named_backers", "selective_accelerator", "paying_customers", "revenue", "hiring")

# Tiers (computed in code, never by a model)
HOT_QUALITY_MIN = 8  # plus legit and strong or medium timing
INTERESTING_QUALITY_MIN = 5  # plus legit
WATCH_QUALITY_MIN = 3
HOT_CAP = 5  # most Hot companies in one daily email
