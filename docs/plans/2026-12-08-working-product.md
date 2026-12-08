# Mini VC Fund: Working Product Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task by task, following the Teaching Protocol in `CLAUDE.md`. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A daily email of up to 5 Hot first-check startups (US and Israel, pre-seed, at most $5M raised), found by several independent sources, researched with fact-checked citations, and scored against Ben's rubric.

**Architecture:** Fixed steps (feeds, merging, saving, emailing) are plain Python. Steps that need judgment are agents: hunters that decide their own searches, a researcher that decides how to dig into each company, and a judge. Every source writes the same `Lead` into one shared pool; companies have an ID plus an identifiers table, so leads without a website are kept and merged later.

**Tech Stack:** Python 3.12, uv, pytest, httpx, trafilatura, exa_py, supabase-py, openai SDK via OpenRouter, google-genai, Gmail SMTP, GitHub Actions.

**Spec:** `docs/sourcing.md` (what to find), `docs/design.md` (overall design). Research basis: Harmonic Scout rebuild (one model plus good tools, traces), InReach DIG and EQT Motherbrain (canonical records, cheap gate before expensive scoring, human labels), Anthropic agent guidance (workflows for fixed steps, agents for open-ended steps, separate citation check).

**Supersedes:** `docs/plans/2026-11-22-sourcing-agents-v1.md` from Task 3 on, and `docs/plans/2026-12-08-first-check-update.md` entirely. Tasks 1 (setup) and 2 (model gateway) are done.

## Audit fixes (approved by Ben, Dec 8)

All 22 fixes from the audit are written into the task text below. Short list, with the task that carries each:

| # | Fix | Task |
|---|---|---|
| 1 | `Lead.extra` uses `field(default_factory=dict)` (a plain `{}` default is not allowed) | 4 |
| 2 | `identifiers`: domain and yc_slug unique; name_key may point to several companies | 5 |
| 3 | `Signal` gains `extra`; signals table gains `extra jsonb`; `Company.extra` is the merge (latest non-empty value wins) | 5, 9 |
| 4 | Knockout code `too_old` added | 9 |
| 5 | `thesis_fit` is judge-only: researcher never reports it; exempt from the finding-id rule | 10, 11 |
| 6 | Unique tool call ids from Gemini; private `_`-prefixed message keys stripped before OpenRouter | 7 |
| 7 | Hunter first choice `gemini-3.5-flash-lite` (Ben could not find his 3.8 Flash limit) | 3 |
| 8 | Day-one flood: `MAX_SCOPE_CHECKS_PER_RUN = 40`, `SPOTTER_CALL_PAUSE_SECONDS = 4`, `MAX_RESEARCH_PER_SOURCE = 4`, ties go to the newest company | 3, 9, 12 |
| 9 | `RESEARCHER_MAX_SEARCHES = 3` per company; confirm Exa's cheapest search type and price in Task 7 | 3, 7, 10 |
| 10 | `total_raised_usd` and `last_round_date` need a URL and quote and are fact-checked; failures become `None` | 10, 11 |
| 11 | Timing signals age: strong up to 90 days, medium up to 365 | 11 |
| 12 | Exa result text is cached per URL; fact check reads the cache; linkedin.com, x.com and twitter.com are never fetched directly | 7, 10 |
| 13 | A domainless lead merges when exactly one company has its name; several means a new record | 5 |
| 14 | App hosting domains (vercel.app, netlify.app, github.io, pages.dev and others) are platforms | 4 |
| 15 | A guessed job board counts only if the board's company name matches the company's name key | 7 |
| 16 | Matching rules written once (`match_company`) and shared by both stores | 5 |
| 17 | Workflow gets a manual run button and a monthly keep-alive | 12 |
| 18 | Row level security on every table; `--check` queries each table by name | 5 |
| 19 | `FEEDBACK_SECRET` and `FEEDBACK_BASE_URL` move to `PHASE2_KEYS` (reported, not required) | 3 |
| 20 | One quote matcher ignores case, extra or invisible spaces, curly quotes and dash styles | 4, 8, 10 |
| 21 | Task 10's live run reports how many quotes failed and how many pages came back empty | 10 |
| 22 | `rubric.md` and `theses.md` stay public; Ben writes them as his own views, nothing confidential | 11 |

## Global Constraints

- Monthly model spend cap: `MONTHLY_CAP_USD = 10.0`; over it, paid jobs use their backup (already in `llm.py`)
- Exa: at most `EXA_DAILY_SEARCH_CAP = 60` searches a day, counted in the database
- Target: countries `("US", "IL")`; total raised at most `MAX_TOTAL_RAISED_USD = 5_000_000`; company founded within `MAX_COMPANY_AGE_YEARS = 3`
- No SEC Form D or Form C anywhere in this plan
- No LinkedIn or X scraping or APIs; LinkedIn, X and Reddit content only as pages returned by Exa search
- Never score school, gender or other demographics
- Tests never call the internet; use fakes and saved fixtures
- Never print, log or commit keys
- Every claim shown to Ben has a URL; quotes are checked in code

## Review Focus

1. Same company from two sources with different URL forms (`https://www.acme.ai/about`, `acme.ai`) must become one record. Test in Task 4.
2. A lead with no website (news post naming a company, stealth founder) must be kept as a record, and merge later when a lead with the same name and a domain arrives. Test in Task 5.
3. Platform links (reddit.com, x.com, linkedin.com, foo.substack.com, techcrunch.com) must never be treated as the company's own domain. Test in Task 4.
4. An agent that never calls its final tool, returns broken JSON, or hits its tool limit must end cleanly with an empty result and a saved trace, and the daily run continues. Test in Task 7.
5. One source failing (yc-oss down, Exa error) must not stop other sources or the email. Test in Task 12.

## File Map

| File | Job |
|---|---|
| `src/minivc/config.py` | All settings (modify) |
| `src/minivc/env.py` | Key check (modify) |
| `src/minivc/leads.py` | `Lead` format, domain and name cleanup |
| `src/minivc/scoring.py` | Research priority, timing level, tier |
| `src/minivc/store.py` | Database interface, in-memory version for tests, Supabase version |
| `supabase/schema.sql` | Tables Ben creates once in Supabase |
| `src/minivc/feeds/yc.py` | YC batch feed |
| `src/minivc/agent.py` | The agent loop shared by all agents |
| `src/minivc/tools.py` | Tools agents can call: search, fetch page, job boards |
| `src/minivc/hunter.py` | Hunter agent and its five missions |
| `src/minivc/scope.py` | Knockouts and in-scope check |
| `src/minivc/researcher.py` | Researcher agent |
| `src/minivc/factcheck.py` | Checks every quote is on its page |
| `src/minivc/judge.py` | Judge agent and tier |
| `rubric.md`, `theses.md` | Ben's scoring rules and investment theses |
| `src/minivc/digest.py` | Daily email |
| `src/minivc/run_daily.py` | Runs everything in order |
| `.github/workflows/daily.yml` | Runs it every morning |

---

### Task 3: Clean up and new settings

**Files:**
- Modify: `src/minivc/config.py`, `src/minivc/env.py`, `.env.example`, `tests/test_env.py`, `tests/test_llm.py` (only if they reference removed names), `CLAUDE.md`, `pyproject.toml`
- Delete: `docs/plans/2026-12-08-first-check-update.md`
- Test: `tests/test_config.py`

**Interfaces:**
- Produces: every name in the config block below; `MODELS["hunter"]`

- [ ] **Step 1: Write the failing test** `tests/test_config.py`

```python
from minivc import config

def test_no_filing_settings_left():
    for name in ("PRESEED_OFFERING_MIN", "PRESEED_OFFERING_MAX", "RECENT_FIRST_SALE_DAYS", "WEIGHTS", "HOT_MIN_SCORE", "MIN_TYPES_FOR_HOT"):
        assert not hasattr(config, name)

def test_new_settings():
    assert config.COUNTRIES == ("US", "IL")
    assert config.MAX_TOTAL_RAISED_USD == 5_000_000
    assert config.EXA_DAILY_SEARCH_CAP == 60
    assert set(config.STRENGTH_POINTS) == {"strong", "medium", "weak"}
    assert "hunter" in config.MODELS
    assert config.HOT_QUALITY_MIN > config.INTERESTING_QUALITY_MIN > config.WATCH_QUALITY_MIN
    assert {"named_backers", "paying_customers", "revenue", "hiring", "selective_accelerator"} <= set(config.LEGIT_CHECKS)
    assert all(k in config.QUALITY_POINTS for k in config.LEGIT_CHECKS)
    assert config.MODELS["hunter"][0] == "gemini:gemini-3.5-flash-lite"
    assert config.MAX_SCOPE_CHECKS_PER_RUN == 40 and config.MAX_RESEARCH_PER_SOURCE == 4
    assert config.RESEARCHER_MAX_SEARCHES == 3 and config.SPOTTER_CALL_PAUSE_SECONDS == 4
```

Also update `tests/test_env.py`: `REQUIRED_KEYS` no longer has `PRODUCT_HUNT_TOKEN`, `FEEDBACK_SECRET` or `FEEDBACK_BASE_URL`; `PHASE2_KEYS == ("FEEDBACK_SECRET", "FEEDBACK_BASE_URL")` (fix 19).

- [ ] **Step 2: Run it.** `uv run pytest tests/test_config.py -v`. Expected: FAIL.

- [ ] **Step 3: Edit `config.py`.** Remove `WEIGHTS`, `PRESEED_OFFERING_MIN`, `PRESEED_OFFERING_MAX`, `RECENT_FIRST_SALE_DAYS`, `HOT_MIN_SCORE`, `INTERESTING_MIN_SCORE`, `MIN_TYPES_FOR_HOT`. Keep `MODELS` entries, `MONTHLY_CAP_USD`, `MAX_RESEARCH_PER_RUN`, `HOT_CAP`, `HALF_LIFE_DAYS`, `WATCHLIST_EXPIRY_DAYS`, `MAX_TOTAL_RAISED_USD`, `MAX_COMPANY_AGE_YEARS`, `JUST_RAISED_WINDOW_DAYS`. Add:

```python
MODELS["hunter"] = ("gemini:gemini-3.5-flash-lite", "openrouter:nvidia/nemotron-3.5-lightning:free")  # write inside the dict literal (fix 7)
COUNTRIES = ("US", "IL")
STRENGTH_POINTS = {"strong": 3.0, "medium": 2.0, "weak": 1.0}
EXA_DAILY_SEARCH_CAP = 60
HUNTER_MAX_SEARCHES = 5       # per mission per day; 5 missions = 25
HUNTER_MAX_TURNS = 8
RESEARCHER_MAX_TOOL_CALLS = 8
RESEARCHER_MAX_SEARCHES = 3   # Exa searches per company; page reads and job boards are free (fix 9)
MAX_SCOPE_CHECKS_PER_RUN = 40 # day-one YC flood (fix 8)
SPOTTER_CALL_PAUSE_SECONDS = 4  # stay under the free tier's per-minute limit (fix 8)
MAX_RESEARCH_PER_SOURCE = 4   # no single source fills the research slots (fix 8)
YC_BATCHES: list[str] = []    # filled in Task 6 after checking yc-oss batch names
QUALITY_POINTS = {
    "founder_market_fit": 2, "built_before": 2, "technical_founder": 1, "team_of_two": 1,
    "named_backers": 2, "selective_accelerator": 2, "product_live": 1, "real_users": 1,
    "paying_customers": 2, "revenue": 2, "hiring": 1, "thesis_fit": 2,
    "red_no_product": -3, "red_vague_claims": -3, "red_services": -3, "red_token_sale": -3,
}
LEGIT_CHECKS = ("named_backers", "selective_accelerator", "paying_customers", "revenue", "hiring")
HOT_QUALITY_MIN = 8
INTERESTING_QUALITY_MIN = 5
WATCH_QUALITY_MIN = 3
```

Keep the plain-language comment style already in the file.

- [ ] **Step 4: Remove `PRODUCT_HUNT_TOKEN`** from `REQUIRED_KEYS` in `env.py`, from `.env.example`, and from `tests/test_env.py`. Tell Ben he may delete that line from his `.env`. Move `FEEDBACK_SECRET` and `FEEDBACK_BASE_URL` into a new `PHASE2_KEYS` tuple: `python -m minivc.env` lists them under "phase 2 (not needed yet)" instead of as MISSING (fix 19).

- [ ] **Step 5: Gemini free tier (decided).** Ben could not find his per-account limit for `gemini-3.8-flash` in AI Studio, so the hunter starts on `gemini-3.5-flash-lite` (fix 7). Revisit once a week of runs shows how many requests the hunters use.

- [ ] **Step 6: Add dependency.** `uv add trafilatura` (turns web pages into clean text).

- [ ] **Step 7: Update docs.** In `CLAUDE.md`, set the plan link to `docs/plans/2026-12-08-working-product.md` (supersedes both older plans from Task 3 on), and replace the rule "No LinkedIn scraping. No X (Twitter) data." with "No LinkedIn or X scraping or APIs. Reddit, LinkedIn and X content only as public pages returned by Exa search." Delete `docs/plans/2026-12-08-first-check-update.md` with `git rm`.

- [ ] **Step 8: Run all tests.** `uv run pytest -v`. Expected: all pass.

- [ ] **Step 9: Commit.** `git add -A && git commit -m "chore: working product plan, remove filing settings, hunter model"` (check `.gitignore` covers `.env` first).

---

### Task 4: Leads and company identity

**Files:**
- Create: `src/minivc/leads.py`
- Test: `tests/test_leads.py`

**Interfaces:**
- Produces:
  - `Lead` frozen dataclass: `name: str`, `url: str | None`, `source: str` (e.g. `"yc"`, `"hunter:us_news"`), `signal: str` (short label), `kind: Literal["timing", "quality", "both"]`, `strength: Literal["strong", "medium", "weak"]`, `evidence_url: str`, `evidence_quote: str` (`""` for feeds), `country: str | None`, `seen_at: date`, `extra: dict = field(default_factory=dict)` (e.g. `yc_slug`, `amount_usd`, `round`, `investors`) (fix 1)
  - `normalize_domain(url: str | None) -> str | None`
  - `name_key(name: str) -> str`
  - `PLATFORM_DOMAINS: frozenset[str]`
  - `quote_matches(quote: str, text: str) -> bool` (fix 20): true when the quote appears in the text after both are lowercased, curly quotes made straight, every dash style made `-`, and all runs of spaces (including non-breaking and zero-width) collapsed to one space. An empty quote never matches. Used by the hunter (Task 8) and fact check (Task 10)

- [ ] **Step 1: Write the failing tests**

```python
def test_domain_forms_match():
    assert normalize_domain("https://www.Acme.ai/about?x=1") == "acme.ai"
    assert normalize_domain("acme.ai") == "acme.ai"
    assert normalize_domain("http://app.acme.ai:8080") == "acme.ai"

def test_two_part_suffix():
    assert normalize_domain("https://www.shalom.co.il/") == "shalom.co.il"

def test_platforms_are_not_company_domains():
    for url in ("https://reddit.com/r/startups/x", "https://x.com/founder", "https://www.linkedin.com/company/acme",
                "https://acme.substack.com/p/launch", "https://techcrunch.com/2026/12/01/acme", "https://github.com/acme"):
        assert normalize_domain(url) is None

def test_app_hosts_are_not_company_domains():  # fix 14
    for url in ("https://acme.vercel.app", "https://acme.netlify.app", "https://acme.github.io/x", "https://acme.pages.dev"):
        assert normalize_domain(url) is None

def test_quote_matches():  # fix 20
    page = "Acme “closed” a $1.2M pre‑seed — led by   Precursor"
    assert quote_matches('closed" a $1.2m pre-seed - led by precursor', page)
    assert not quote_matches("raised a Series A", page)
    assert not quote_matches("", page)

def test_bad_input():
    assert normalize_domain(None) is None
    assert normalize_domain("not a url") is None

def test_name_key():
    assert name_key("Acme, Inc.") == name_key("ACME inc") == "acme"
    assert name_key("Acme Labs Ltd") == "acme labs"
    assert name_key("Acme AI") != name_key("Acme")
```

- [ ] **Step 2: Run.** Expected: FAIL (module missing).
- [ ] **Step 3: Implement.** Registrable domain = last two labels, or last three when the last two are a known two-part suffix (`co.il`, `org.il`, `ac.il`, `co.uk`, `com.au`). `PLATFORM_DOMAINS` covers social sites, blog hosts (any subdomain of substack.com, medium.com, notion.site, wordpress.com, beehiiv.com), news sites the hunters read, github.com, ycombinator.com, luma.com, lu.ma, app hosting domains (vercel.app, netlify.app, github.io, pages.dev, herokuapp.com, webflow.io, framer.website, framer.app, wixsite.com, carrd.co, bubbleapps.io; fix 14), and Exa result hosts that are clearly not companies. `name_key` lowercases, removes punctuation and legal suffixes only (inc, llc, ltd, corp, co, gmbh), collapses spaces.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.** `feat: lead format and company identity rules`

---

### Task 5: Database

**Files:**
- Create: `src/minivc/store.py`, `supabase/schema.sql`, `src/minivc/scoring.py` (priority only in this task)
- Modify: `src/minivc/llm.py` (log each call through a callback)
- Test: `tests/test_store.py`, `tests/test_scoring.py`

**Interfaces:**
- Consumes: `Lead`, `normalize_domain`, `name_key`
- Produces:
  - `Signal` dataclass: `source, signal, kind, strength, evidence_url, evidence_quote, seen_at, extra: dict` (fix 3)
  - `Company` dataclass: `id: str, name: str, domain: str | None, country: str | None, status: str, tier: str | None, signals: list[Signal], extra: dict` where `extra` is the merge of its signals' `extra`, latest non-empty value per key wins (fix 3). List and dict fields use `field(default_factory=...)`
  - `match_company(lead: Lead, find: Callable[[str, str], list[str]], has_domain: Callable[[str], str | None]) -> str | None` (fix 16): the matching rules in one place; `find(kind, value)` returns company ids for an identifier, `has_domain(company_id)` returns that company's domain. Both stores call it
  - `Store` Protocol with:
    - `add_lead(lead: Lead) -> tuple[str, bool]` (company id, created new)
    - `get_company(company_id: str) -> Company`
    - `set_status(company_id: str, status: str, reason: str = "") -> None` (statuses: `new`, `in_scope`, `out_of_scope`, `researched`)
    - `set_tier(company_id: str, tier: str) -> None`
    - `companies_with_status(status: str) -> list[Company]`
    - `save_trace(company_id: str | None, agent: str, trace: dict) -> str`
    - `save_judgment(company_id: str, judgment: dict) -> None`
    - `judgments_for_day(day: date) -> list[tuple[Company, dict]]`
    - `log_llm_call(task: str, model: str, input_tokens: int, output_tokens: int, cost_usd: float) -> None`
    - `month_spend(today: date) -> float`
    - `exa_searches_today(today: date) -> int` and `count_exa_search(today: date) -> None`
    - `cached_page(url: str) -> str | None` and `cache_page(url: str, text: str) -> None`
  - `MemoryStore` (tests) and `SupabaseStore(client)` (real), both satisfy `Store`
  - `scoring.priority(signals: list[Signal], today: date) -> float`

- [ ] **Step 1: Write the failing tests** `tests/test_store.py` (run against `MemoryStore`)

```python
def lead(**kw):  # helper building a Lead with defaults; name="Acme", url="https://acme.ai", source="yc", ...
    ...

def test_same_domain_two_sources_one_company():
    s = MemoryStore()
    a, new_a = s.add_lead(lead(url="https://www.acme.ai", source="yc"))
    b, new_b = s.add_lead(lead(url="acme.ai/pricing", source="hunter:us_news", evidence_url="https://techcrunch.com/x"))
    assert a == b and new_a and not new_b
    assert len(s.get_company(a).signals) == 2

def test_lead_without_website_is_kept_then_merged():
    s = MemoryStore()
    a, _ = s.add_lead(lead(name="Acme Inc.", url=None, source="hunter:founder_posts"))
    assert s.get_company(a).domain is None
    b, new = s.add_lead(lead(name="ACME", url="https://acme.ai", source="yc"))
    assert a == b and not new
    assert s.get_company(a).domain == "acme.ai"

def test_name_does_not_merge_two_different_domains():
    s = MemoryStore()
    a, _ = s.add_lead(lead(name="Acme", url="https://acme.ai"))
    b, _ = s.add_lead(lead(name="Acme", url="https://acme.health"))
    assert a != b

def test_domainless_lead_joins_the_only_company_with_that_name():  # fix 13
    s = MemoryStore()
    a, _ = s.add_lead(lead(name="Acme", url="https://acme.ai", source="yc"))
    b, new = s.add_lead(lead(name="Acme Inc", url=None, source="hunter:us_news", evidence_url="https://techcrunch.com/y"))
    assert a == b and not new

def test_domainless_lead_with_two_namesakes_stays_separate():  # fix 13
    s = MemoryStore()
    a, _ = s.add_lead(lead(name="Acme", url="https://acme.ai"))
    b, _ = s.add_lead(lead(name="Acme", url="https://acme.health"))
    c, new = s.add_lead(lead(name="Acme", url=None, source="hunter:us_news", evidence_url="https://techcrunch.com/z"))
    assert new and c not in (a, b)

def test_company_extra_merges_signals():  # fix 3
    s = MemoryStore()
    a, _ = s.add_lead(lead(extra={"round": "pre-seed"}))
    s.add_lead(lead(source="hunter:us_news", evidence_url="https://techcrunch.com/q", extra={"amount_usd": 1_500_000}))
    assert s.get_company(a).extra == {"round": "pre-seed", "amount_usd": 1_500_000}

def test_duplicate_signal_ignored():
    s = MemoryStore()
    a, _ = s.add_lead(lead())
    s.add_lead(lead())
    assert len(s.get_company(a).signals) == 1

def test_month_spend():
    s = MemoryStore()
    s.log_llm_call("judge", "openrouter:x", 10, 10, 0.25)
    s.log_llm_call("judge", "openrouter:x", 10, 10, 0.50)
    assert s.month_spend(date.today()) == 0.75
```

`tests/test_scoring.py`:

```python
def test_signals_stack_across_sources_not_within():
    today = date(2026, 12, 8)
    one = [sig(source="yc", strength="strong", seen_at=today)]
    same_source_twice = one + [sig(source="yc", strength="strong", seen_at=today, evidence_url="other")]
    two_sources = one + [sig(source="hunter:us_news", strength="medium", seen_at=today)]
    assert priority(same_source_twice, today) == priority(one, today) == 3.0
    assert priority(two_sources, today) == 5.0

def test_decay_half_life():
    today = date(2026, 12, 8)
    old = [sig(strength="strong", seen_at=today - timedelta(days=30))]
    assert priority(old, today) == pytest.approx(1.5)
```

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Write `supabase/schema.sql`.** Tables: `companies` (uuid id, name, domain nullable, country, status default `new`, tier, extra jsonb, created_at, updated_at), `identifiers` (kind, value, company_id; primary key kind+value+company_id; a partial unique index on kind+value where kind is `domain` or `yc_slug`, so a name key may point to several companies but a domain or YC slug to one (fix 2); kinds `domain`, `name_key`, `yc_slug`), `signals` (company_id, source, signal, kind, strength, evidence_url, evidence_quote, seen_at, extra jsonb default '{}' (fix 3); unique company_id+source+evidence_url), `traces`, `judgments`, `decisions` (for phase 2), `llm_calls`, `exa_searches` (day, count), `page_cache` (url primary key, text, fetched_at, origin: `fetch` or `exa`). End the file with `alter table ... enable row level security` for every table and no policies, so only the service key (which bypasses it) can read or write (fix 18).
- [ ] **Step 4: Implement `match_company` and `add_lead`.** Rules, written once in `match_company` (fix 16): (1) domain match; (2) `yc_slug` match; (3) `name_key` match: a lead with a domain joins a namesake only if that company has no domain or the same domain; a lead with no domain joins only when exactly one company has that name key, and several namesakes mean a new record (fix 13). A new domain fills in a domainless company. Every lead adds its identifiers and its `extra` to the signal.
- [ ] **Step 5: Implement `priority`:** per source keep the strongest decayed signal (`STRENGTH_POINTS[strength] * 0.5 ** (age_days / HALF_LIFE_DAYS)`), then sum across sources.
- [ ] **Step 6: Hook spend logging.** `LLM.__init__` gets `on_call: Callable[[str, LLMResult], None] = lambda task, r: None`, called after every model call with the task name. `run_daily` (Task 12) wires `on_call` to `store.log_llm_call` and `over_cap` to `store.month_spend(today) >= MONTHLY_CAP_USD`. Add one test in `tests/test_llm.py` that `on_call` fires.
- [ ] **Step 7: Run.** Expected: PASS.
- [ ] **Step 8: Ben creates the tables.** Walk Ben through pasting `supabase/schema.sql` into the Supabase SQL editor and clicking Run. Then run `uv run python -m minivc.store --check`, which connects and reads zero rows from each expected table by name, printing OK or MISSING per table (the API cannot list tables; no data written) (fix 18).
- [ ] **Step 9: Commit.** `feat: company pool with identity matching and spend log`

---

### Task 6: YC feed

**Files:**
- Create: `src/minivc/feeds/__init__.py`, `src/minivc/feeds/yc.py`, `tests/fixtures/yc_batch.json` (5 to 10 real entries saved once, trimmed)
- Test: `tests/test_feed_yc.py`

**Interfaces:**
- Produces: `parse_yc_batch(data: list[dict], today: date) -> list[Lead]`; `fetch_yc(client: httpx.Client, batches: list[str], today: date) -> list[Lead]`

- [ ] **Step 1: Check batch names.** Open the yc-oss API listing and find the slug of the current batch (and the next one if it has started). Set `config.YC_BATCHES` and tell Ben which batch it is and when its Demo Day is.
- [ ] **Step 2: Save the fixture** from one real batch file, keeping a US company, an Israel company, a company elsewhere, an inactive company, one without a website.
- [ ] **Step 3: Write the failing tests**

```python
def test_keeps_active_us_and_israel_only():
    leads = parse_yc_batch(load_fixture(), today)
    assert {l.country for l in leads} <= {"US", "IL"}
    assert all(l.source == "yc" and l.kind == "both" and l.strength == "strong" for l in leads)

def test_lead_fields():
    l = next(l for l in parse_yc_batch(load_fixture(), today) if l.url)
    assert l.extra["yc_slug"] and l.signal.startswith("YC ")
    assert l.evidence_url.startswith("https://www.ycombinator.com/companies/")

def test_missing_website_still_a_lead():
    assert any(l.url is None for l in parse_yc_batch(load_fixture(), today))
```

- [ ] **Step 4: Implement.** Country from `regions`/`all_locations`. Signal label `"YC <batch>"`. `fetch_yc` raises on HTTP errors (the daily run catches them).
- [ ] **Step 5: Run.** Expected: PASS. Then a live check: `uv run python -m minivc.feeds.yc` prints how many leads it found (free).
- [ ] **Step 6: Commit.** `feat: YC batch feed`

---

### Task 7: Agent loop and tools

This is the heart of the project: what makes something an agent. Explain it to Ben as "a loop: the model reads, picks a tool, we run it, give it the result, repeat until it calls the finish tool or runs out of turns."

**Files:**
- Create: `src/minivc/agent.py`, `src/minivc/tools.py`, `tests/fakes.py` (scripted fake LLM, fake Exa, fake HTTP)
- Modify: `src/minivc/llm.py` (always: unique Gemini tool call ids and stripping of `_`-prefixed message keys before OpenRouter, fix 6; Gemini multi-step tool calls only if Step 6 fails)
- Test: `tests/test_agent.py`, `tests/test_tools.py`

**Interfaces:**
- Consumes: `LLM.complete(task, messages, tools)`, `LLMResult.tool_calls`, `Store`
- Produces:
  - `Tool` dataclass: `name: str, description: str, parameters: dict (JSON schema), run: Callable[..., str]`
  - `AgentResult` dataclass: `final: dict | None, trace: dict, cost_usd: float, stopped: Literal["finished", "max_turns", "error"]`
  - `run_agent(llm, task: str, system: str, user: str, tools: list[Tool], finish: Tool, max_turns: int, max_tool_calls: int | None = None) -> AgentResult`
  - `exa_search_tool(exa, store: Store, today: date, per_run_cap: int) -> Tool` (arguments `query`, `days_back`, `num_results` at most 10; returns numbered results with title, URL, date and highlight text; refuses with a plain message past the per-run cap or the daily cap; saves each result's returned text in `page_cache` with origin `exa`, so quotes can be checked later without fetching the page, fix 12). Before writing it, check Exa's current docs and prices with Context7 and use the cheapest search type that returns dates and highlights; tell Ben the cost of 60 searches a day (fix 9)
  - `fetch_page_tool(client, store) -> Tool` (returns clean text cut to 8,000 characters with a note if cut; uses `page_cache`)
  - `job_boards_tool(client, store) -> Tool` (tries Greenhouse, Lever and Ashby public boards by name guesses; counts a board only when the board's own company name has the same `name_key` as the company, fix 15; returns open roles with titles and links, or "no public job board found")
  - `fetch_page_text(client, store, url: str) -> str | None` (used by fact check; cache first; never fetches linkedin.com, x.com or twitter.com, returning only cached Exa text for them, fix 12)

- [ ] **Step 1: Write the failing tests** `tests/test_agent.py` with a scripted fake LLM

```python
def test_runs_tools_then_finishes():
    llm = FakeLLM([call("search", {"q": "x"}), call("finish", {"answer": 1})])
    r = run_agent(llm, "hunter", "sys", "go", [echo_tool("search")], finish_tool(), max_turns=5)
    assert r.stopped == "finished" and r.final == {"answer": 1}
    assert [s["tool"] for s in r.trace["steps"]] == ["search", "finish"]

def test_never_finishes_stops_at_max_turns():
    llm = FakeLLM([call("search", {"q": "x"})] * 10)
    r = run_agent(llm, "hunter", "sys", "go", [echo_tool("search")], finish_tool(), max_turns=3)
    assert r.stopped == "max_turns" and r.final is None and len(r.trace["steps"]) == 3

def test_text_reply_without_tool_is_nudged_once_then_stops():
    llm = FakeLLM([text("done!"), text("still text")])
    r = run_agent(llm, "hunter", "sys", "go", [], finish_tool(), max_turns=5)
    assert r.stopped == "error" and r.final is None

def test_tool_error_goes_back_to_model():
    llm = FakeLLM([call("boom", {}), call("finish", {"answer": 2})])
    r = run_agent(llm, "hunter", "sys", "go", [raising_tool("boom")], finish_tool(), max_turns=5)
    assert r.stopped == "finished" and "error" in r.trace["steps"][0]["result"].lower()

def test_tool_call_cap():
    llm = FakeLLM([call("search", {"q": "x"})] * 5 + [call("finish", {"answer": 3})])
    r = run_agent(llm, "researcher", "sys", "go", [echo_tool("search")], finish_tool(), max_turns=10, max_tool_calls=2)
    assert sum(1 for s in r.trace["steps"] if s["tool"] == "search" and "limit" not in s["result"].lower()) == 2
```

`tests/test_tools.py`: daily Exa cap refuses the 61st search; fetch uses cache on the second call; job boards returns "no public job board found" when all three return 404; a board whose company name does not match is ignored (fix 15); long pages are cut with a note; search results are cached with origin `exa`, and `fetch_page_text` on a linkedin.com or x.com URL makes no HTTP request (fix 12).

`tests/test_llm.py` additions (fix 6): two Gemini tool calls in different turns get different ids; a message with a `_gemini_content` key reaches the OpenRouter client without it.

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement `run_agent`.** OpenAI message format. Bad tool arguments or tool exceptions come back to the model as an error message. A plain text reply gets one nudge ("call a tool or finish"); a second text reply stops with `error`. Trace records every step: tool, arguments, result (first 2,000 characters), tokens, cost.
- [ ] **Step 4: Implement the tools** with clear one-paragraph descriptions written for the model (when to use it, what it returns).
- [ ] **Step 5: Run.** Expected: PASS.
- [ ] **Step 6: Live smoke test.** `uv run python -m minivc.agent --smoke` runs a two-search agent on the hunter model (free tier, about 2 Exa searches). Known risk: Gemini may reject multi-step tool conversations that lose its "thought signatures". If it fails, make `GeminiProvider` keep the raw Gemini content of each assistant turn in the message (for example under a `_gemini_content` key the other provider ignores) and send it back unchanged; add a test with a fake. If it still fails, switch the hunter's first choice to the researcher model and tell Ben the cost effect.
- [ ] **Step 7: Commit.** `feat: agent loop and research tools`

---

### Task 8: Hunter agent

**Files:**
- Create: `src/minivc/hunter.py`, `src/minivc/prompts/hunter.md`
- Test: `tests/test_hunter.py`

**Interfaces:**
- Consumes: `run_agent`, `exa_search_tool`, `fetch_page_tool`, `Lead`, `Store`
- Produces:
  - `Mission` dataclass: `name: str, goal: str, starter_queries: list[str], country_hint: str | None`
  - `MISSIONS: list[Mission]` with names `us_news`, `israel_news`, `investor_posts`, `founder_posts`, `accelerators` (goals and patterns from `docs/sourcing.md`)
  - `leads_from_report(report: dict, mission: Mission, seen_text: str, today: date) -> list[Lead]`
  - `run_mission(llm, exa, client, store, mission: Mission, today: date) -> list[Lead]`

The finish tool is `report_leads` with a list of `{name, website, signal, kind, strength, evidence_url, evidence_quote, country, round, amount_usd, investors}`.

- [ ] **Step 1: Write the failing tests**

```python
def test_quote_must_come_from_this_run():
    report = {"leads": [good_lead(quote="closed a $1.2M pre-seed"), good_lead(name="Fake", quote="never shown")]}
    leads = leads_from_report(report, MISSIONS[0], seen_text="Acme closed a $1.2M pre-seed led by Precursor", today=today)
    assert [l.name for l in leads] == ["Acme"]

def test_out_of_target_dropped():
    report = {"leads": [good_lead(amount_usd=12_000_000), good_lead(name="Berlin Co", country="DE"), good_lead(name="SeriesA", round="Series A")]}
    assert leads_from_report(report, MISSIONS[0], seen_text=ALL_QUOTES, today=today) == []

def test_source_label():
    l = leads_from_report({"leads": [good_lead()]}, MISSIONS[1], seen_text=ALL_QUOTES, today=today)[0]
    assert l.source == "hunter:israel_news"

def test_failed_run_returns_no_leads(fake_store):
    llm = FakeLLM([text("hmm"), text("hmm")])
    assert run_mission(llm, FakeExa(), FakeHTTP(), fake_store, MISSIONS[0], today) == []
    assert fake_store.traces  # trace still saved
```

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Write `prompts/hunter.md`:** target, not wanted, strength definitions, "only report companies you saw evidence for in this run; copy the quote exactly", "prefer the company's own website; leave website empty if unknown", search budget. Mission goal and starter queries are added per run.
- [ ] **Step 4: Implement.** `seen_text` is every full tool result from the run joined (not the 2,000 character trace copies); quote check uses `quote_matches` (fix 20). Drop leads with `amount_usd > MAX_TOTAL_RAISED_USD`, country outside `COUNTRIES` (unknown is kept), or round of Series A or later.
- [ ] **Step 5: Run.** Expected: PASS.
- [ ] **Step 6: Live run of one mission.** `uv run python -m minivc.hunter us_news` prints leads found, Exa searches used and cost. Show Ben the leads and the trace; ask whether they look like his target. Adjust the prompt once if not.
- [ ] **Step 7: Commit.** `feat: hunter agent with five missions`

---

### Task 9: Scope check

**Files:**
- Create: `src/minivc/scope.py`
- Test: `tests/test_scope.py`

**Interfaces:**
- Produces:
  - `KNOCKOUTS: dict[str, str]` reason code to plain explanation (`over_5m`, `series_a_plus`, `outside_geo`, `fund_or_spv`, `services`, `side_project`, `no_company`, `too_old` (fix 4))
  - `hard_knockout(company: Company) -> str | None` (from `company.extra` and `company.country` only, no AI; fix 3)
  - `scope_check(llm, client, store, company: Company) -> tuple[bool, str]` (hard knockout first; then the `spotter` model reads the homepage and answers JSON `{operating_startup, side_project, services_firm, fund, country, founded_year, notes}`)

- [ ] **Step 1: Write the failing tests**

```python
def test_hard_knockouts():
    assert hard_knockout(company(extra={"amount_usd": 8_000_000})) == "over_5m"
    assert hard_knockout(company(extra={"round": "Series A"})) == "series_a_plus"
    assert hard_knockout(company(country="DE")) == "outside_geo"
    assert hard_knockout(company()) is None

def test_model_says_agency():
    llm = FakeLLM([json_reply(operating_startup=False, services_firm=True)])
    assert scope_check(llm, FakeHTTP(homepage="We build MVPs for clients"), store, company()) == (False, "services")

def test_no_website_passes_to_researcher():
    ok, reason = scope_check(FakeLLM([]), FakeHTTP(), store, company(domain=None))
    assert ok and reason == "no website yet"

def test_old_company_out():
    llm = FakeLLM([json_reply(operating_startup=True, founded_year=2015)])
    assert scope_check(llm, FakeHTTP(homepage="..."), store, company()) == (False, "too_old")
```

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.** Homepage unreachable: in scope with reason "site unreachable" (the researcher decides). Sets status `in_scope` or `out_of_scope` with reason. `founded_year` older than `MAX_COMPANY_AGE_YEARS` gives `too_old`. Pause `SPOTTER_CALL_PAUSE_SECONDS` between model calls; the daily run checks at most `MAX_SCOPE_CHECKS_PER_RUN` companies, highest priority first, and the rest stay `new` for the next day (fix 8).
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit.** `feat: scope check`

---

### Task 10: Researcher and fact check

**Files:**
- Create: `src/minivc/researcher.py`, `src/minivc/prompts/researcher.md`, `src/minivc/factcheck.py`
- Test: `tests/test_researcher.py`, `tests/test_factcheck.py`

**Interfaces:**
- Consumes: `run_agent`, the three tools, `Store`, `Company`
- Produces:
  - Finish tool `submit_findings` with `findings: list[{id, check, value: "yes"|"no"|"unknown", url, quote}]` where `check` is a key of `QUALITY_POINTS` except `thesis_fit`, which only the judge decides (fix 5), plus `website`, `founded_year`, `last_round`, `one_liner`, and three checked fields each shaped `{value, url, quote}`: `raising_now`, `total_raised_usd`, `last_round_date` (fix 10)
  - `research(llm, exa, client, store, company: Company, today: date) -> dict | None` (saves trace; returns the submitted findings or `None`; Exa search tool built with `per_run_cap=RESEARCHER_MAX_SEARCHES`, fix 9)
  - `fact_check(findings: dict, client, store) -> dict` (same shape; every `yes` finding whose quote is not on its page becomes `"unknown"` with `"failed_check": True`; `raising_now`, `total_raised_usd` and `last_round_date` whose quote fails become `None` with `"failed_check": True` (fix 10); quote check uses `quote_matches` and `fetch_page_text`, which reads cached Exa text first (fixes 12, 20); adds `checked: int`, `failed: int`, `empty_pages: int`)

- [ ] **Step 1: Write the failing tests** `tests/test_factcheck.py`

```python
def test_quote_on_page_kept():
    http = FakeHTTP(pages={"https://acme.ai/customers": "Trusted by   Mount Sinai and NYU Langone"})
    out = fact_check(findings([f("paying_customers", "yes", "https://acme.ai/customers", "trusted by Mount Sinai")]), http, store)
    assert out["findings"][0]["value"] == "yes" and out["failed"] == 0

def test_quote_missing_becomes_unknown():
    http = FakeHTTP(pages={"https://acme.ai": "Welcome"})
    out = fact_check(findings([f("revenue", "yes", "https://acme.ai", "$40K MRR")]), http, store)
    assert out["findings"][0]["value"] == "unknown" and out["findings"][0]["failed_check"]

def test_page_down_becomes_unknown():
    out = fact_check(findings([f("revenue", "yes", "https://gone.ai", "x")]), FakeHTTP(), store)
    assert out["findings"][0]["value"] == "unknown"

def test_unchecked_round_date_dropped():  # fix 10
    http = FakeHTTP(pages={"https://acme.ai": "Welcome"})
    out = fact_check(findings([], last_round_date={"value": "2026-11-01", "url": "https://acme.ai", "quote": "raised in November"}), http, store)
    assert out["last_round_date"]["value"] is None and out["last_round_date"]["failed_check"]

def test_linkedin_quote_checked_from_exa_cache():  # fix 12
    store.cache_page("https://www.linkedin.com/posts/x", "We just closed our pre-seed")
    out = fact_check(findings([f("named_backers", "yes", "https://www.linkedin.com/posts/x", "closed our pre-seed")]), FakeHTTP(), store)
    assert out["findings"][0]["value"] == "yes"
```

`tests/test_researcher.py`: first user message contains the company name, domain and every signal with its evidence URL; a scripted run returns findings and saves a trace; a run that never submits returns `None`; the tool call cap is `RESEARCHER_MAX_TOOL_CALLS`; a `thesis_fit` finding from the researcher is dropped (fix 5).

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Write `prompts/researcher.md`:** target and red flags from `docs/sourcing.md`; one line per check describing what counts as yes; "every yes needs a URL and an exact quote from that page"; "unknown is fine"; "check the company's own site, job boards, and search for funding news and founder backgrounds"; never consider school or demographics.
- [ ] **Step 4: Implement.** Model task `researcher`. Quote match ignores case and extra spaces.
- [ ] **Step 5: Run.** Expected: PASS.
- [ ] **Step 6: Live run on one real company** from the YC feed. Show Ben the trace step by step and the fact check result, including how many quotes failed and how many pages came back empty (fix 21). If many pages are empty (sites that only show text in a browser), note it for phase 2; do not add a workaround now.
- [ ] **Step 7: Commit.** `feat: researcher agent with fact check`

---

### Task 11: Judge and tiers

**Files:**
- Create: `src/minivc/judge.py`, `src/minivc/prompts/judge.md`, `rubric.md`, `theses.md`
- Modify: `src/minivc/scoring.py`
- Test: `tests/test_judge.py`, `tests/test_scoring.py`

**Interfaces:**
- Consumes: checked findings, `Company`, `QUALITY_POINTS`, `LEGIT_CHECKS`
- Produces:
  - `scoring.timing_level(signals: list[Signal], findings: dict, today: date) -> Literal["strong", "medium", "weak", "none"]`
  - `scoring.quality_score(checks: dict[str, str]) -> int` (sum of points for `"yes"` checks)
  - `scoring.tier(checks: dict[str, str], timing: str, total_raised_usd: float | None) -> Literal["Hot", "Interesting", "Watchlist", "Pass"]`
  - `judge(llm, company: Company, findings: dict, rubric: str, theses: str) -> dict` returning `{checks: {check: yes/no/unknown}, finding_ids: {check: [ids]}, thesis: str | None, summary: str, why_now: str, risk: str}`; tier is computed in code, never by the model
  - `judge_and_save(llm, store, company, findings, today) -> dict` (adds `quality`, `timing`, `tier`, saves judgment, sets tier)

- [ ] **Step 1: Ben writes `rubric.md` and `theses.md`** (fix 22). Both files are public in the repo, so they hold Ben's own views and nothing confidential. Claude suggests a structure from the `docs/sourcing.md` quality signals and asks questions (healthcare included); the words are Ben's. Both are done before Step 6.
- [ ] **Step 2: Write the failing tests**

```python
def test_hot_needs_legit_quality_and_timing():
    strong = {"named_backers": "yes", "paying_customers": "yes", "founder_market_fit": "yes", "built_before": "yes"}  # 8 points, legit
    assert tier(strong, "strong", 1_500_000) == "Hot"
    assert tier(strong, "medium", None) == "Hot"
    assert tier(strong, "none", None) == "Interesting"

def test_not_legit_never_hot():
    team_only = {"founder_market_fit": "yes", "built_before": "yes", "technical_founder": "yes", "team_of_two": "yes", "thesis_fit": "yes"}
    assert tier(team_only, "strong", None) != "Hot"

def test_over_5m_is_pass():
    assert tier({"named_backers": "yes", "revenue": "yes"}, "strong", 9_000_000) == "Pass"

def test_red_flag_drags_down():
    assert quality_score({"named_backers": "yes", "red_token_sale": "yes"}) == -1

def test_timing_levels():
    assert timing_level([sig(kind="both", strength="strong", seen_at=today)], {}, today) == "strong"
    assert timing_level([], {"raising_now": {"value": "yes"}}, today) == "strong"
    assert timing_level([], {"last_round_date": "2026-05-01"}, today) == "medium"
    assert timing_level([], {"last_round_date": {"value": "2026-05-01"}}, today) == "medium"
    assert timing_level([], {"last_round_date": {"value": "2025-01-01"}}, today) == "none"

def test_timing_signals_age():  # fix 11
    assert timing_level([sig(kind="both", strength="strong", seen_at=today - timedelta(days=120))], {}, today) == "medium"
    assert timing_level([sig(kind="both", strength="strong", seen_at=today - timedelta(days=400))], {}, today) == "none"
```

`tests/test_judge.py`: the judge's tier field, if the model sends one, is ignored; a check marked yes with no finding id is turned to unknown, except `thesis_fit`, which needs only a named thesis (fix 5); findings marked `failed_check` are shown to the model as unknown.

- [ ] **Step 3: Run.** Expected: FAIL.
- [ ] **Step 4: Implement.** Timing: strongest of (timing or both signals by strength, where a strong signal counts as strong for 90 days, medium up to `JUST_RAISED_WINDOW_DAYS`, then nothing; fix 11), `raising_now` yes is strong, last round within 90 days strong, within `JUST_RAISED_WINDOW_DAYS` medium. Only fact-checked values of `raising_now`, `last_round_date` and `total_raised_usd` are used (fix 10). `thesis_fit` is yes only when the judge names a thesis from `theses.md` (fix 5). Tier rules: Pass if total raised over the cap; Hot if any `LEGIT_CHECKS` is yes and quality at least `HOT_QUALITY_MIN` and timing strong or medium; Interesting if legit and quality at least `INTERESTING_QUALITY_MIN`; Watchlist if quality at least `WATCH_QUALITY_MIN`; else Pass. Model task `judge`.
- [ ] **Step 5: Run.** Expected: PASS.
- [ ] **Step 6: Live judge** on the company researched in Task 10. Show Ben the checks, summary, and computed tier; ask if he agrees.
- [ ] **Step 7: Commit.** `feat: judge with code-computed tiers`

---

### Task 12: Daily run, email, schedule (first working product)

**Files:**
- Create: `src/minivc/digest.py`, `src/minivc/run_daily.py`, `.github/workflows/daily.yml`
- Test: `tests/test_digest.py`, `tests/test_run_daily.py`

**Interfaces:**
- Consumes: everything above
- Produces:
  - `build_digest(items: list[tuple[Company, dict]], day: date) -> tuple[str, str]` (subject, HTML body)
  - `send_email(subject: str, html: str) -> None` (Gmail SMTP with `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`, sends to `GMAIL_ADDRESS`)
  - `run_daily(deps: Deps, today: date, send: bool = True) -> dict` (returns counts per stage and errors per source); `Deps` bundles llm, exa, http client, store
  - `python -m minivc.run_daily [--dry-run]` (dry run prints the email instead of sending)

- [ ] **Step 1: Write the failing tests**

```python
def test_one_source_failing_does_not_stop_run():
    deps = fake_deps(yc_fails=True)
    report = run_daily(deps, today, send=False)
    assert "yc" in report["errors"] and report["leads"]["hunter:us_news"] > 0
    assert report["email_built"]

def test_research_limit():
    report = run_daily(fake_deps(many_companies=30), today, send=False)
    assert report["researched"] <= MAX_RESEARCH_PER_RUN

def test_highest_priority_researched_first():
    ...  # company with signals from two sources is researched before one with a single weak signal

def test_one_source_cannot_fill_research():  # fix 8
    report = run_daily(fake_deps(yc_companies=30, hunter_companies=3), today, send=False)
    assert report["researched_by_source"]["yc"] <= MAX_RESEARCH_PER_SOURCE

def test_scope_check_limit():  # fix 8
    report = run_daily(fake_deps(yc_companies=60), today, send=False)
    assert report["scope_checked"] <= MAX_SCOPE_CHECKS_PER_RUN

def test_digest_caps_hot_and_shows_links():
    subject, html = build_digest(items_with(hot=7, interesting=3), today)
    assert html.count('class="hot"') == HOT_CAP
    assert "https://" in html and "Interesting" in html

def test_empty_day_still_sends_short_email():
    subject, html = build_digest([], today)
    assert "No Hot companies today" in html
```

- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement `run_daily`** order: YC feed and five hunter missions (each in its own try block) then `add_lead` for every lead; scope check up to `MAX_SCOPE_CHECKS_PER_RUN` `new` companies, highest priority first; research the top `MAX_RESEARCH_PER_RUN` `in_scope` companies by `priority`, at most `MAX_RESEARCH_PER_SOURCE` whose first signal came from the same source, ties going to the most recently found company (fix 8); fact check; judge and save; build and send the digest from today's judgments. Wire `LLM(on_call=..., over_cap=...)` to the store. Print a one-screen summary: leads per source, merged, knocked out, researched, tiers, Exa searches, cost today and this month.
- [ ] **Step 4: Implement the digest.** Hot: name, website, one line, why now, top 3 checked findings with links, risk, which sources found it. Interesting: name, one line, link. Footer: counts and month spend.
- [ ] **Step 5: Run.** Expected: PASS.
- [ ] **Step 6: Live dry run.** `uv run python -m minivc.run_daily --dry-run`. Review the email with Ben. Then a real run that sends it.
- [ ] **Step 7: Schedule.** `daily.yml`: runs weekdays and Sunday at about 7:10 AM New York time (cron in UTC, explain the conversion), sets up uv, runs `uv run python -m minivc.run_daily`, reads keys from GitHub Actions secrets. Walk Ben through adding each secret in GitHub (Settings, Secrets and variables, Actions); he types the values himself. Add `workflow_dispatch` so it can be run by hand, and a monthly keep-alive (a second scheduled job that keeps the workflow active), because GitHub turns off schedules in public repos after 60 days with no commits (fix 17); explain both to Ben. Trigger it once by hand from the Actions tab.
- [ ] **Step 8: Commit and push.** `feat: daily run and email`. The working product is done.

---

## Phase 2: tuning (separate plan, written after a week of real emails)

- Meet/Watch/Pass buttons in the email (Supabase Edge Function, signed links); every click saved as a label
- Test set: 20 hand-labeled companies, growing to 100; measure precision of the top 5 and recall before changing prompts
- Weekly watchlist recheck: cheap checks first (job boards, new search hits, homepage changes), research again only if something changed
- Sunday roundup
- Unclear name matches: AI decides same, different or unsure; unsure goes to Ben
- NYC pitch nights, Talent (Specter), directories and grants missions
- Scoreboard: lead time against the earliest public announcement
- Weekly trace review: 10 Meets and 10 Passes, sorted by failure type
