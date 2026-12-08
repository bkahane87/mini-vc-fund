"""All settings in one place: which model does which job, spending limits, scoring rules.

Model strings are "<provider>:<model id>". Provider is "gemini" (Google AI Studio, direct)
or "openrouter". Model IDs are copied exactly from Google's model list and
openrouter.ai/api/v1/models (checked 2026-12-04).
"""

# Job name -> (first choice, backup)
MODELS: dict[str, tuple[str, str]] = {
    # High volume, simple yes/no: cheapest Gemini, on the free tier. Backup: one pinned free open source model.
    # (google/gemma-4-31b-it:free was the first pick but returned 429 "provider busy" on 2026-12-04.)
    "spotter": ("gemini:gemini-3.5-flash-lite", "openrouter:nvidia/nemotron-3.5-lightning:free"),
    # Multi-step web research with tools, the highest volume paid job. Haiku is 20x cheaper than Sonnet;
    # the test set (plan 2) checks whether its research is good enough. Backup: newest Gemini Flash.
    "researcher": ("openrouter:anthropic/claude-haiku-5.5", "gemini:gemini-3.8-flash"),
    # Applies scoring rules and explains: quality matters. Same backup.
    "judge": ("openrouter:anthropic/claude-sonnet-5.5", "gemini:gemini-3.8-flash"),
}

# Spending
MONTHLY_CAP_USD = 10.0  # past this, paid (Claude) jobs switch to their backup for the rest of the month
MAX_RESEARCH_PER_RUN = 10  # most companies the researcher looks at per daily run

# Tiers (score = fit 0-10 x signal strength)
HOT_MIN_SCORE = 8.0
INTERESTING_MIN_SCORE = 5.0
MIN_TYPES_FOR_HOT = 1  # different source types needed for Hot; raised once more spotters exist
HOT_CAP = 5  # most Hot companies in one daily alert

# Signals
HALF_LIFE_DAYS = 30  # a signal loses half its weight every 30 days
WATCHLIST_EXPIRY_DAYS = 90  # single signal companies drop off after 90 days with nothing new
WEIGHTS: dict[str, float] = {
    "form_d_open": 2.0,  # Form D, amount sold below amount offered: raising now
    "form_d_recent": 2.0,  # Form D, first sale within RECENT_FIRST_SALE_DAYS
    "form_c_open": 1.0,  # live crowdfunding offering (Form C): weaker evidence
}

# First check target (docs/sourcing.md)
MAX_TOTAL_RAISED_USD = 5_000_000  # total raised at most $5M
PRESEED_OFFERING_MIN = 100_000  # Form D offering size counted as a pre-seed round
PRESEED_OFFERING_MAX = 5_000_000
MAX_COMPANY_AGE_YEARS = 3  # incorporated within the last 3 years
RECENT_FIRST_SALE_DAYS = 90  # a closed round still counts if its first sale was this recent
JUST_RAISED_WINDOW_DAYS = 365  # "just took a first check" window for Hot
