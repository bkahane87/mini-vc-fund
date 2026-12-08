# Plan Update: First Check Sourcing

> **For agentic workers:** this file supersedes `docs/plans/2026-11-22-sourcing-agents-v1.md` from Task 3 onward. Tasks 1 and 2 are done. Read `docs/sourcing.md` first. For tasks marked "v1 with amendments", follow the v1 task text and apply the amendments here. Teaching protocol in `CLAUDE.md` still applies to every step.

**Goal:** first working version that finds pre-seed companies from SEC Form D filings, checks they are real operating startups, researches them with cited evidence, judges them against Ben's rubric, and emails Ben the Hot ones daily.

## What changed and why

- Target is now first check companies (raising a pre-seed now, or raised one in the last 12 months, total raised at most $5M), not product launches
- Launches spotter (Show HN, Product Hunt) removed; Ben judged those sources to be mostly side projects
- First spotter is Live Raises from SEC Form D (and Form C at the end)
- New scope check step resolves each company's website and rejects agencies, funds and non-operating companies
- Researcher records a traction level, founder evidence, backers and open roles
- Judge scores against Ben's `rubric.md` and `theses.md`, with timing and legitimacy gates for Hot

## Impact on finished work

- **Task 1 (env check):** no new keys for this plan. SEC requests need a User-Agent with a contact email; use `GMAIL_ADDRESS`. A Specter key arrives in plan 2.
- **Task 2 (model gateway):** unchanged. `config.py` gains these settings:
  - `MAX_TOTAL_RAISED_USD = 5_000_000`
  - `PRESEED_OFFERING_MIN = 100_000`, `PRESEED_OFFERING_MAX = 5_000_000`
  - `MAX_COMPANY_AGE_YEARS = 3`
  - `RECENT_FIRST_SALE_DAYS = 90`
  - `JUST_RAISED_WINDOW_DAYS = 365`
  - `MAX_RESEARCH_PER_RUN = 10`
  - `MODELS`: researcher first choice `claude-haiku-5.5`, judge first choice `claude-sonnet-5.5` (Ben's split decision); backups unchanged
  - `WEIGHTS`: add `form_d_open: 2`, `form_d_recent: 2`, `form_c_open: 1`; remove `show_hn` and `product_hunt_launch`
- Nothing built so far is thrown away.

## Task order

| Task | What | Source |
|---|---|---|
| 3 | Company key matching | v1 Task 3, unchanged |
| 4 | Live Raises spotter (Form D) | NEW, below |
| 5 | Database and store | v1 Task 5 with amendments |
| 6 | Scope check and knockouts | NEW, replaces v1 Task 6 |
| 7 | Researcher | v1 Task 7 with amendments |
| 8 | Rubric, scoring and judge | v1 Task 8 with amendments |
| 9 | Scoreboard | v1 Task 9 with amendment |
| 10 to 12 | Emails, feedback, pipeline and schedule | v1 with amendments |
| 13 | Form C spotter | NEW, last |

---

### Task 4: Live Raises spotter (Form D)

**Files:**
- Create: `src/minivc/spotters/__init__.py`, `src/minivc/spotters/live_raises.py`, `src/minivc/models.py`
- Test: `tests/test_live_raises.py`, fixtures in `tests/fixtures/`: a trimmed EDGAR daily form index, and Form D XML for an operating startup, a pooled investment fund, a $15M offering, an amendment, a company incorporated over five years ago, and an indefinite offering

**Before writing the parser:** download one real recent Form D primary document and one daily form index, confirm field names and the index format against them, and save trimmed copies as fixtures. Do not write field names from memory.

**Interfaces:**
- Produces in `minivc.models`: `@dataclass(frozen=True) class Lead` with `source_type: str`, `signal_kind: str`, `name: str`, `seen_at: datetime`, `source_url: str`, `url: str | None = None`, `company_key: str | None = None`, `description: str | None = None`, `state: str | None = None`, `amount_offered: float | None = None`, `amount_sold: float | None = None`, `first_sale_date: date | None = None`, `raising_now: bool | None = None`, `year_incorporated: int | None = None`, `industry: str | None = None`, `people: tuple[str, ...] = ()` (names and listed roles only)
- `list_form_d_filings(index_text: str) -> list[dict]`: form type `D` only (amendments `D/A` skipped); keys `company`, `cik`, `filed`, `path`
- `parse_form_d(xml_text: str, filing_url: str, now: datetime) -> Lead | None`: `source_type="live_raises"`; `signal_kind` is `form_d_open` when amount sold is below amount offered, else `form_d_recent`; returns `None` on unparsable XML
- `is_first_check(lead: Lead, now: datetime) -> bool`, all must hold:
  - industry is not a pooled investment fund and not a real estate group
  - `PRESEED_OFFERING_MIN <= amount_offered <= PRESEED_OFFERING_MAX`; for an indefinite offering, use amount sold
  - `amount_sold <= MAX_TOTAL_RAISED_USD`
  - incorporated within `MAX_COMPANY_AGE_YEARS` (a filing that says over five years ago fails)
  - round open, or first sale within `RECENT_FIRST_SALE_DAYS`
- `fetch_live_raises(client: httpx.Client, now: datetime, days: int = 1) -> list[Lead]`: reads the EDGAR daily form index for each day, fetches each Form D primary document, returns leads passing `is_first_check`. User-Agent `"minivc research <GMAIL_ADDRESS>"`; at most 8 requests a second; a filing that fails is logged and skipped
- Form D has no website field, so `url` and `company_key` stay `None` here; Task 6 resolves them

- [ ] **Step 1: Write the failing tests**

```python
def test_amendments_are_skipped():
    rows = list_form_d_filings(load_text("daily_index.idx"))
    assert all(r["form"] == "D" for r in rows)

def test_fund_is_rejected():
    assert not is_first_check(parse_form_d(load_text("form_d_fund.xml"), URL, NOW), NOW)

def test_large_offering_is_rejected():
    assert not is_first_check(parse_form_d(load_text("form_d_large.xml"), URL, NOW), NOW)

def test_old_company_is_rejected():
    assert not is_first_check(parse_form_d(load_text("form_d_old.xml"), URL, NOW), NOW)

def test_open_round_marks_raising_now():
    lead = parse_form_d(load_text("form_d_operating.xml"), URL, NOW)
    assert lead.raising_now is True and lead.signal_kind == "form_d_open"
    assert is_first_check(lead, NOW)

def test_indefinite_offering_uses_amount_sold():
    lead = parse_form_d(load_text("form_d_indefinite.xml"), URL, NOW)
    assert lead.amount_offered is None and is_first_check(lead, NOW) == (lead.amount_sold <= 5_000_000)

def test_bad_xml_returns_none():
    assert parse_form_d("<not valid", URL, NOW) is None
```

- [ ] **Step 2: Run to fail.** `uv run pytest tests/test_live_raises.py -v` Expected: FAIL, import error.
- [ ] **Step 3: Implement** with Python's built-in XML parser. Teaching focus: what a Form D is, what XML is, why this spotter needs no AI, and why the filters are plain code.
- [ ] **Step 4: Run all tests.** Expected: PASS.
- [ ] **Step 5: Live check.** `uv run python -m minivc.spotters.live_raises --days 3 --print` prints company, state, amount offered, amount sold, raising now, and the filing link. Ben reads the list and says which look real.
- [ ] **Step 6: Commit.** `git commit -m "feat: live raises spotter from SEC Form D"`

---

### Task 5 amendments (database)

- `companies` table gains: `legal_name`, `state`, `total_raised numeric`, `raising_now boolean`, `first_check_date date`, `stage text default 'pre_seed'`
- `Store` gains `update_company_funding(company_id: str, total_raised: float | None, raising_now: bool | None, first_check_date: date | None) -> None`
- `save_lead` uses `lead.company_key`, which Task 6 fills; leads without a key are never saved
- Signal kinds now include `form_d_open`, `form_d_recent`, `form_c_open`
- The duplicate test uses two Form D leads with the same company key instead of Show HN and Product Hunt

---

### Task 6: Scope check and knockouts (replaces v1 Task 6)

**Files:**
- Create: `src/minivc/scope.py`, `src/minivc/prompts/scope.md`
- Test: `tests/test_scope.py`

**Interfaces:**
- `KNOCKOUT_REASONS = ("no_website", "agency_or_services", "fund_or_real_estate", "too_much_raised", "too_old", "outside_geo", "not_operating", "scope_error")`
- `resolve_website(lead: Lead, search: Callable[[str], list[dict]], llm: LLM) -> str | None`: Exa search for `"<legal name> <state>"`, top 5 results; the spotter model picks the official company site or none; returns `company_key(url)`
- `scope_check(lead: Lead, homepage_text: str, llm: LLM) -> tuple[bool, str | None, str | None]` returning (keep, knockout reason, one-line description). The model reads the first 6,000 characters of the homepage and answers JSON `{"operating_startup": bool, "agency_or_services": bool, "country": str, "description": str}`. Keep only operating startups, not agencies, in the US or Israel
- Uses the `"spotter"` task in the gateway (Gemini Flash Lite, free)

- [ ] **Step 1: Write the failing tests**

```python
def test_no_website_is_knocked_out(fake_search_empty, fake_llm):
    assert resolve_website(LEAD, fake_search_empty, fake_llm) is None

def test_agency_is_knocked_out(fake_llm_json):
    fake_llm_json.reply = {"operating_startup": True, "agency_or_services": True, "country": "US", "description": "dev shop"}
    assert scope_check(LEAD, "We build apps for clients", fake_llm_json)[:2] == (False, "agency_or_services")

def test_outside_geo_is_knocked_out(fake_llm_json):
    fake_llm_json.reply = {"operating_startup": True, "agency_or_services": False, "country": "DE", "description": "x"}
    assert scope_check(LEAD, "...", fake_llm_json)[1] == "outside_geo"

def test_israel_is_kept(fake_llm_json):
    fake_llm_json.reply = {"operating_startup": True, "agency_or_services": False, "country": "IL", "description": "AI for clinics"}
    assert scope_check(LEAD, "...", fake_llm_json) == (True, None, "AI for clinics")

def test_malformed_reply_is_scope_error(fake_llm_json):
    fake_llm_json.raw = "not json"
    assert scope_check(LEAD, "...", fake_llm_json)[:2] == (False, "scope_error")
```

- [ ] **Step 2: Run to fail.** Expected: FAIL.
- [ ] **Step 3: Implement.** Teaching focus: rules in code where possible, model judgment only where code cannot decide, and why every knockout is logged with its reason.
- [ ] **Step 4: Run all tests.** Expected: PASS.
- [ ] **Step 5: Live check.** Run Task 4's live check plus scope check; print kept companies with domain and description, and knocked out ones with reason.
- [ ] **Step 6: Commit.** `git commit -m "feat: scope check and knockouts"`

---

### Task 7 amendments (researcher)

- Prompt requires, each with a source link or "unknown":
  - traction level 0 to 4 (ladder in `docs/sourcing.md`) with the link proving the highest level
  - founder evidence: what each founder built or ran before, and experience in the problem area; never school or demographics
  - backers: named investors, accelerator, grants
  - red flags from `docs/sourcing.md`
- New tool `ats_jobs(domain: str) -> str`: tries the public Greenhouse, Lever and Ashby job board endpoints for slugs derived from the domain; returns open role titles or "none found"
- `ResearchResult` gains `traction_level: int | None`, `backers: list[str]`, `hiring_roles: list[str]`
- Added test: a traction level with no supporting cited fact is stored as `None`

### Task 8 amendments (rubric, scoring, judge)

- **Before coding:** Ben writes `rubric.md` (5 to 8 criteria in his own words, his knockouts, two examples of great companies and two of basic ones, each with why) and `theses.md`. Claude asks questions and suggests structure; the words are Ben's.
- `final_tier` gains two gates; Hot also requires:
  - `in_window`: raising now, or first check within `JUST_RAISED_WINDOW_DAYS`
  - `legit`: any of named investors or accelerator, `traction_level >= 3`, open hiring roles, Form C revenue above zero
- The judge returns a score per rubric criterion with cited fact IDs or `"unknown"`
- Added tests: a company outside the window is never Hot; a company with no legitimacy evidence is never Hot

### Task 9 amendment (scoreboard)

- Lead time now runs from first flag to the company's next round: a later Form D with a larger offering. Funding news detection of seed rounds arrives in plan 2.

### Tasks 10 to 12 amendments

- Email card shows: raising now or raised (date and amount from Form D), backers, traction level with its link, rubric highlights, filing link
- Pipeline sources start as `[fetch_live_raises]`; order is spotter, scope check, save, research, judge
- `MAX_RESEARCH_PER_RUN = 10`

### Task 13: Form C spotter (last task of this plan)

- `parse_form_c(xml_text: str, filing_url: str, now: datetime) -> Lead | None`: fills website, funding portal, offering deadline, revenue and employee count; `signal_kind="form_c_open"`
- Same `is_first_check` limits; consumer retail is knocked out by scope check
- Tests mirror Task 4, plus: revenue from the filing is stored as a fact with the filing link

---

## Plan 2 (after one to two weeks of daily runs)

YC current batch; funding news and investor "why we invested" posts; accelerator and demo day lists; founder posts on Reddit, X, LinkedIn and blogs through Exa; Specter talent; directories (Start-Up Nation Finder, Work at a Startup, Wellfound, TrustMRR); grants; signal roles and the departure rule; the 100 company test set; model comparison; Friday review.
