# Sourcing Agents v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task, in teaching mode (see Teaching Protocol). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** First working version of Ben's mini VC fund: the Launches spotter finds companies on Show HN and Product Hunt, a researcher and judge score them, and Ben gets a daily Hot alert, a Sunday roundup, one click feedback and a Form D scoreboard.

**Architecture:** Plain Python package `minivc`. Spotters fetch public data with ordinary code, then a model decides which items are real companies. Everything is stored in Supabase keyed by company domain. A researcher agent (tool calling loop with Exa search) gathers cited facts, deterministic Python computes signal strength, and a judge model assigns fit and tier. GitHub Actions runs it daily; a Supabase Edge Function records feedback clicks.

**Tech Stack:** Python 3.12, uv, pytest, httpx, openai SDK (pointed at OpenRouter), google-genai, exa_py, supabase-py, python-dotenv, smtplib (Gmail), Supabase Postgres and Edge Functions (TypeScript), GitHub Actions.

**Spec:** Mini VC Fund: Sourcing Agents Design (Claude Doc, https://claude.ai/artifact/XCjVkdxVvFrZ94Kq9tdErk). Copy its text into `docs/design.md` in Task 1 so executors can read it.

**Scope:** Design phases 1 to 5. Phases 6 to 9 (YC, Talent, Stage, Hiring spotters, Reddit, test set, model comparison, Friday review, polish) get a second plan once this one runs daily.

## Teaching Protocol

Ben is not technical and is learning. Every task follows this loop. It is also written into the repo's `CLAUDE.md` in Task 1 so every Claude Code session follows it.

1. **Before:** explain in plain language what the task builds, why it exists in the design, and what will happen when it runs. Define every new term and add it to `GLOSSARY.md`.
2. **Model choice:** whenever a task picks a model, say why (cost, quality, what would change the pick).
3. **Build:** Ben asks Claude Code (the Code tab in the Claude desktop app) to do the task. Claude Code runs commands, including tests, after Ben approves each one; before each command it says in one line what the command does. Ben types API keys into `.env` and GitHub secrets himself and never pastes them into the chat.
4. **After:** walk through the code file by file in plain language. Ask Ben to explain back in one or two sentences what the code does. Do not move on until he can.
5. **Log:** Ben adds two to four lines to `LEARNING.md`: what was built, what he learned, what confused him.
6. Never paste or print API keys. Never commit `.env`.

## Global Constraints

- Python 3.12, managed with uv; tests with pytest; no test touches the network (fixtures and fakes only); live checks are separate commands
- Budget as close to free as possible; monthly model spend cap `MONTHLY_CAP_USD = 10.0`; past the cap, Claude calls switch to the Gemini backup
- No X (Twitter) data; no LinkedIn scraping; only public professional information stored
- Code repo is public; `.env`, data and keys stay private
- Every fact stored by the researcher has a source URL; the judge may cite only stored fact IDs
- Judge ignores school, gender and other pedigree or demographic traits
- Daily alert: Hot companies only, at most 5, nothing sent on quiet days
- Sunday roundup: top 15 to 20 of the week, watchlist movers, hit rate, lead time wins
- Score = fit (0 to 10) × signal strength; signals decay by half every 30 days; watchlist entries expire after 90 days with no new signal
- Starting weights: `show_hn` 1, `product_hunt_launch` 1 (later plans add stealth founder 3, demo day or cohort 2, founding engineer post 2, GitHub or HF traction 1)
- Only signals from different source types stack; within one source type only the strongest decayed signal counts
- Model lineup: spotters on Gemini Flash (free tier), backup `openrouter/free`; emails are rendered by plain code, no model; researcher and judge on Claude Sonnet 5.5 via OpenRouter, backup Gemini Flash; exact model IDs copied from AI Studio and openrouter.ai into `config.py`
- Researcher runs only on leads the spotter classified as companies, at most `MAX_RESEARCH_PER_RUN = 15` per day

## Review Focus

1. A lead hosted on a shared domain (github.com/org/repo, someone.substack.com, app.vercel.app, notion.site page) must not merge unrelated companies. Test in Task 3.
2. The same company found by Show HN and Product Hunt on the same day becomes one company with two signals, and rerunning the same day adds no duplicate signals. Test in Task 5.
3. Gemini free tier returns a rate limit error mid run: the call falls back to the backup model and the run continues. Test in Task 2.
4. The researcher returns a fact with no URL, or the judge cites a fact ID that does not exist: the fact is dropped and the citation rejected. Tests in Tasks 6 and 8.
5. A missing Product Hunt token or a failing source skips that source with a logged warning instead of killing the daily run. Test in Task 12.

---

### Task 1: Setup and project skeleton

**Files:**
- Create: `pyproject.toml` (via `uv init`), `src/minivc/__init__.py`, `src/minivc/env.py`, `.gitignore`, `.env.example`, `CLAUDE.md`, `LEARNING.md`, `GLOSSARY.md`, `README.md`, `docs/design.md`, `docs/plans/2026-11-22-sourcing-agents-v1.md`
- Test: `tests/test_env.py`

**Interfaces:**
- Produces: `REQUIRED_KEYS: tuple[str, ...]` and `check_env(env: Mapping[str, str]) -> dict[str, bool]` in `minivc.env`; `load_env() -> None` (loads `.env` via python-dotenv)

- [ ] **Step 1: Install tools on the Mac (explain each first)**

Claude Code is the Code tab in the Claude desktop app, so nothing to install for it. All installs run inside Claude Code and need no Mac password: git via Apple's Command Line Tools (`xcode-select --install` opens an Apple dialog; Ben clicks Install), uv via its official installer script, and gh via `brew install gh` if Homebrew already exists, otherwise the official macOS release zip unpacked into `~/.local/bin`. The only Terminal step is `gh auth login --web`, because it is an interactive sign in. Verify: `git --version`, `uv --version` and `gh auth status` each succeed. If the terminal folder issue from the newsletter project reappears, fix it here before moving on (teach `pwd`, `ls`, `cd`).

- [ ] **Step 2: Create accounts and keys (Ben does this in the browser; Claude explains what each is for)**

OpenRouter (set a monthly limit of $10 on the key; optional one time $10 credit), Google AI Studio (Gemini key), Exa, Supabase (new project `minivc`), Product Hunt developer token, Gmail app password (requires 2 step verification), Specter (account only, used in plan 2).

- [ ] **Step 3: Create the repo**

The folder `~/mini-vc-fund` already exists and already holds `CLAUDE.md` and this plan; keep both.

```bash
cd ~/mini-vc-fund
git init
uv init --package --name minivc --python 3.12
uv add httpx openai google-genai exa_py supabase python-dotenv
uv add --dev pytest
gh repo create mini-vc-fund --public --source .
```

`.gitignore` includes `.env`, `.venv/`, `__pycache__/`. `.env.example` lists every key name with empty values. `CLAUDE.md` (already present) holds the Teaching Protocol. Ben exports the design doc as Markdown (Export menu under the doc's name) and saves it as `docs/design.md`.

- [ ] **Step 4: Write the failing test**

```python
from minivc.env import REQUIRED_KEYS, check_env

def test_required_keys_listed():
    assert set(REQUIRED_KEYS) == {
        "OPENROUTER_API_KEY", "GEMINI_API_KEY", "EXA_API_KEY",
        "SUPABASE_URL", "SUPABASE_SERVICE_KEY", "PRODUCT_HUNT_TOKEN",
        "GMAIL_ADDRESS", "GMAIL_APP_PASSWORD", "FEEDBACK_SECRET", "FEEDBACK_BASE_URL",
    }

def test_check_env_reports_missing_and_empty():
    result = check_env({"OPENROUTER_API_KEY": "x", "EXA_API_KEY": ""})
    assert result["OPENROUTER_API_KEY"] is True
    assert result["EXA_API_KEY"] is False
    assert result["GEMINI_API_KEY"] is False
```

- [ ] **Step 5: Run it to see it fail**

Run: `uv run pytest tests/test_env.py -v` Expected: FAIL, `ModuleNotFoundError` or `ImportError`.

- [ ] **Step 6: Implement `check_env` and `load_env` in `src/minivc/env.py`**

Add `python -m minivc.env` entry that loads `.env` and prints each key name with OK or MISSING (never the value).

- [ ] **Step 7: Run tests and the live check**

Run: `uv run pytest -v` Expected: PASS. Run: `uv run python -m minivc.env` Expected: every key OK except `FEEDBACK_BASE_URL` (filled in Task 11).

- [ ] **Step 8: Commit**

```bash
git add -A && git commit -m "chore: project skeleton, env check, teaching files" && git push -u origin main
```

---

### Task 2: Model client with routing and fallback

**Files:**
- Create: `src/minivc/config.py`, `src/minivc/llm.py`
- Test: `tests/test_llm.py`

**Interfaces:**
- Produces in `minivc.config`: `MODELS: dict[str, tuple[str, str]]` mapping task name to (first choice, backup) for tasks `"spotter"`, `"researcher"`, `"judge"`; plus `MONTHLY_CAP_USD`, `MAX_RESEARCH_PER_RUN`, `HOT_MIN_SCORE = 8.0`, `INTERESTING_MIN_SCORE = 5.0`, `MIN_TYPES_FOR_HOT = 1`, `HOT_CAP = 5`, `HALF_LIFE_DAYS = 30`, `WATCHLIST_EXPIRY_DAYS = 90`, `WEIGHTS: dict[str, float]`. Model strings are prefixed `gemini:` or `openrouter:`.
- Produces in `minivc.llm`: `@dataclass class LLMResult: text: str; model: str; input_tokens: int; output_tokens: int; cost_usd: float; tool_calls: list[dict]`
- `class Provider(Protocol): def complete(self, model: str, messages: list[dict], tools: list[dict] | None, json_mode: bool) -> LLMResult`
- `class RateLimited(Exception)`
- `class LLM: def __init__(self, providers: dict[str, Provider], over_cap: Callable[[], bool] = lambda: False)`; `def complete(self, task: str, messages: list[dict], tools: list[dict] | None = None, json_mode: bool = False) -> LLMResult`
- `GeminiProvider()` and `OpenRouterProvider()` real implementations; OpenRouter via `openai.OpenAI(base_url="https://openrouter.ai/api/v1")` with `extra_body={"usage": {"include": True}}` so cost comes back; Gemini free tier cost recorded as 0.0

- [ ] **Step 1: Write the failing tests**

```python
def test_routes_task_to_first_choice(fake_providers):
    llm = LLM(fake_providers)
    assert llm.complete("judge", [{"role": "user", "content": "hi"}]).model == MODELS["judge"][0]

def test_falls_back_on_rate_limit(fake_providers):
    fake_providers["gemini"].raise_next = RateLimited()
    result = LLM(fake_providers).complete("spotter", [{"role": "user", "content": "hi"}])
    assert result.model == MODELS["spotter"][1]

def test_over_cap_uses_backup_for_claude_tasks(fake_providers):
    result = LLM(fake_providers, over_cap=lambda: True).complete("researcher", [{"role": "user", "content": "hi"}])
    assert result.model == MODELS["researcher"][1]

def test_unknown_task_raises(fake_providers):
    with pytest.raises(KeyError):
        LLM(fake_providers).complete("nope", [])
```

`fake_providers` is a pytest fixture in `tests/conftest.py`: one fake per prefix that returns `LLMResult(text="ok", model=<model it was called with>, ...)` and raises `raise_next` once if set.

- [ ] **Step 2: Run to see them fail.** `uv run pytest tests/test_llm.py -v` Expected: FAIL, import error.

- [ ] **Step 3: Implement `config.py` and `llm.py`**

Map provider errors to `RateLimited`: HTTP 429 and Gemini `RESOURCE_EXHAUSTED`. Fallback happens once; a second failure raises.

- [ ] **Step 4: Run tests.** Expected: PASS.

- [ ] **Step 5: Live ping (teaching: what an API call, a token and a cost are)**

Add `python -m minivc.llm` that sends "Reply with one word: ready" for each task and each backup and prints model, tokens and cost. Run it. Expected: six replies, Gemini cost 0.0, Claude cost a fraction of a cent.

- [ ] **Step 6: Commit.** `git commit -m "feat: model client with routing, fallback and spend cap"`

---

### Task 3: Company key matching

**Files:**
- Create: `src/minivc/matching.py`
- Test: `tests/test_matching.py`

**Interfaces:**
- Produces: `company_key(url: str) -> str | None`; `SHARED_HOSTS: frozenset[str]`

Rules: lowercase; drop scheme, `www.`, port, query and fragment. For hosts in `SHARED_HOSTS` (`github.com`, `gitlab.com`, `huggingface.co`, `medium.com`, `producthunt.com`, `ycombinator.com`, `news.ycombinator.com`, `linkedin.com`, `x.com`, `twitter.com`, `youtube.com`, `notion.site`, `docs.google.com`) the key is host plus first path segment, and `None` when there is no path segment. Subdomains of `substack.com`, `vercel.app`, `netlify.app`, `github.io`, `pages.dev`, `framer.website` keep the full host. Otherwise the key is the registrable domain (last two labels, last three when the second to last is `co`, `com` or `org` followed by a two letter country code, as in `acme.co.il`). Empty or unparsable input returns `None`.

- [ ] **Step 1: Write the failing tests**

```python
@pytest.mark.parametrize("url,key", [
    ("https://www.Acme.ai/pricing?ref=hn", "acme.ai"),
    ("http://app.acme.ai", "acme.ai"),
    ("https://github.com/acme-labs/agent", "github.com/acme-labs"),
    ("https://github.com", None),
    ("https://jane.substack.com/p/why", "jane.substack.com"),
    ("https://tool.vercel.app", "tool.vercel.app"),
    ("https://acme.co.il/en", "acme.co.il"),
    ("https://www.producthunt.com/posts/acme", "producthunt.com/posts"),
    ("", None),
    ("not a url", None),
])
def test_company_key(url, key):
    assert company_key(url) == key
```

Note for Ben: the Product Hunt case shows why spotters must pass the product's own website, not its listing page; Task 4 does that.

- [ ] **Step 2: Run to fail.** Expected: FAIL, import error.
- [ ] **Step 3: Implement with `urllib.parse`.** No new dependency.
- [ ] **Step 4: Run tests.** Expected: PASS.
- [ ] **Step 5: Commit.** `git commit -m "feat: company key matching"`

---

### Task 4: Launches spotter, fetching (plain code, no AI)

**Files:**
- Create: `src/minivc/models.py`, `src/minivc/spotters/__init__.py`, `src/minivc/spotters/launches.py`
- Test: `tests/test_launches_fetch.py`, fixtures `tests/fixtures/hn_show.json`, `tests/fixtures/ph_posts.json`

**Interfaces:**
- Produces in `minivc.models`: `@dataclass(frozen=True) class Lead: source_type: str; signal_kind: str; name: str; url: str; text: str; seen_at: datetime; source_url: str; company_key: str | None = None; description: str | None = None`
- `parse_hn(payload: dict, now: datetime) -> list[Lead]` (Algolia `search_by_date?tags=show_hn` response; `url` is the story URL, `source_url` the HN item link; stories without a URL are skipped)
- `parse_ph(payload: dict, now: datetime) -> list[Lead]` (GraphQL `posts(order: NEWEST)` response with `name`, `tagline`, `website`, `url`; `url` is `website`)
- `fetch_launches(client: httpx.Client, now: datetime, since_hours: int = 24) -> list[Lead]`; sets `company_key` via `company_key(url)`; drops leads whose key is `None`
- `source_type` is `"launches"`; `signal_kind` is `"show_hn"` or `"product_hunt_launch"`

- [ ] **Step 1: Save fixtures.** Ben runs the two real requests once (commands given in this step by Claude Code) and saves trimmed responses with 3 items each, including one HN story with no URL and one PH post whose website is a github.com repo.
- [ ] **Step 2: Write the failing tests**

```python
def test_parse_hn_skips_stories_without_url():
    leads = parse_hn(load("hn_show.json"), NOW)
    assert len(leads) == 2
    assert all(l.signal_kind == "show_hn" and l.source_type == "launches" for l in leads)
    assert leads[0].source_url.startswith("https://news.ycombinator.com/item?id=")

def test_parse_ph_uses_website_not_listing():
    leads = parse_ph(load("ph_posts.json"), NOW)
    assert all("producthunt.com" not in l.url for l in leads)

def test_fetch_sets_company_key(monkeypatch_transport):
    leads = fetch_launches(monkeypatch_transport, NOW)
    assert all(l.company_key for l in leads)
```

`monkeypatch_transport` is an `httpx.Client(transport=httpx.MockTransport(...))` fixture returning the two fixtures.

- [ ] **Step 3: Run to fail.** Expected: FAIL.
- [ ] **Step 4: Implement.** Product Hunt request sends `Authorization: Bearer $PRODUCT_HUNT_TOKEN`.
- [ ] **Step 5: Run tests.** Expected: PASS.
- [ ] **Step 6: Live check.** `uv run python -m minivc.spotters.launches --print` Expected: a list of today's launches with name, key and URL.
- [ ] **Step 7: Commit.** `git commit -m "feat: launches spotter fetch for Show HN and Product Hunt"`

---

### Task 5: Database and store

**Files:**
- Create: `supabase/migrations/001_init.sql`, `src/minivc/store.py`
- Test: `tests/test_store.py`

**Interfaces:**
- Produces in `minivc.models`: `Signal(source_type: str, signal_kind: str, weight: float, seen_at: datetime, url: str)`, `Fact(claim: str, source_url: str, source_date: date | None)`, `Company(id: str, key: str, name: str, first_seen: datetime, last_signal_at: datetime)`
- `class Store(Protocol)` with:
  - `upsert_company(key: str, name: str, seen_at: datetime) -> Company`
  - `add_signal(company_id: str, signal: Signal) -> bool` (False when that company already has a signal with that URL)
  - `signals_for(company_id: str) -> list[Signal]`
  - `add_facts(company_id: str, facts: list[Fact]) -> list[str]` (returns fact IDs)
  - `facts_for(company_id: str) -> list[tuple[str, Fact]]`
  - `companies_with_signal_since(since: datetime) -> list[Company]`
  - `save_score(company_id: str, run_date: date, fit: int, strength: float, score: float, tier: str, reason: str, model: str) -> None`
  - `scores_since(since: date) -> list[dict]` (keys: company_id, run_date, fit, strength, score, tier, reason)
  - `latest_decision(company_id: str) -> str | None`
  - `decisions_since(since: datetime) -> list[dict]` (keys: company_id, decision, reason, decided_at)
  - `log_run(agent: str, model: str, input_tokens: int, output_tokens: int, cost_usd: float) -> None`
  - `month_spend(now: datetime) -> float`
  - `add_round(company_id: str, source: str, filed_at: date, url: str, lead_time_days: int) -> bool` (False if that URL already recorded)
  - `rounds_since(since: date) -> list[dict]`
  - `get_company(company_id: str) -> Company`
  - `save_trace(company_id: str, run_date: date, agent: str, trace: list[dict]) -> None`
- `MemoryStore()` and `SupabaseStore(client)` both implement it
- `save_lead(store: Store, lead: Lead) -> tuple[Company, bool]` (bool is whether a new signal was added; weight from `WEIGHTS[lead.signal_kind]`)

Tables in `001_init.sql`: `companies` (unique `key`), `signals` (unique `company_id, url`), `facts`, `scores`, `decisions` (check `decision in ('meet','watch','pass')`), `runs`, `rounds` (unique `url`), `traces` (company_id, run_date, agent, trace jsonb). Row level security on, no public policies; the pipeline uses the service key.

- [ ] **Step 1: Write the failing tests** (run against `MemoryStore`; the same test functions run against Supabase when `RUN_LIVE=1`)

```python
def test_same_company_two_sources_one_record(store):
    c1, new1 = save_lead(store, lead(kind="show_hn", url="https://acme.ai", src="hn/1"))
    c2, new2 = save_lead(store, lead(kind="product_hunt_launch", url="https://www.acme.ai/x", src="ph/1"))
    assert c1.id == c2.id and new1 and new2
    assert len(store.signals_for(c1.id)) == 2

def test_rerun_adds_no_duplicate_signal(store):
    save_lead(store, lead(kind="show_hn", url="https://acme.ai", src="hn/1"))
    _, new = save_lead(store, lead(kind="show_hn", url="https://acme.ai", src="hn/1"))
    assert new is False

def test_month_spend_sums_current_month_only(store):
    store.log_run("judge", "m", 10, 10, 0.50)
    assert store.month_spend(NOW) == pytest.approx(0.50)
```

Signal `url` is the lead's `source_url`, so two launches of one product on different sites count separately.

- [ ] **Step 2: Run to fail.** Expected: FAIL.
- [ ] **Step 3: Implement both stores and `save_lead`.**
- [ ] **Step 4: Run tests.** Expected: PASS.
- [ ] **Step 5: Apply the migration.** Ben pastes `001_init.sql` into the Supabase SQL editor and runs it. Then `RUN_LIVE=1 uv run pytest tests/test_store.py -v` Expected: PASS against Supabase (tests clean up their rows).
- [ ] **Step 6: Commit.** `git commit -m "feat: database schema and store"`

---

### Task 6: Spotter classification (first AI step)

**Files:**
- Create: `src/minivc/prompts/spotter.md`, `src/minivc/classify.py`
- Test: `tests/test_classify.py`

**Interfaces:**
- Consumes: `LLM.complete("spotter", ..., json_mode=True)`, `Lead`
- Produces: `classify_leads(leads: list[Lead], llm: LLM, batch_size: int = 20) -> list[Lead]` returning only leads judged to be a company or a team forming one, each with `description` set to one plain line

Prompt asks for JSON `{"items": [{"index": int, "is_company": bool, "description": str}]}`. Side projects, tutorials, open source libraries with no company intent, and big established companies are `is_company: false`.

- [ ] **Step 1: Write the failing tests**

```python
def test_keeps_only_companies(fake_llm_json):
    fake_llm_json.reply = {"items": [{"index": 0, "is_company": True, "description": "AI bookkeeping"},
                                     {"index": 1, "is_company": False, "description": "tutorial"}]}
    kept = classify_leads([lead_a, lead_b], fake_llm_json)
    assert [l.name for l in kept] == [lead_a.name]
    assert kept[0].description == "AI bookkeeping"

def test_malformed_json_keeps_nothing_and_does_not_crash(fake_llm_json):
    fake_llm_json.raw = "not json"
    assert classify_leads([lead_a], fake_llm_json) == []
```

- [ ] **Step 2: Run to fail.** Expected: FAIL.
- [ ] **Step 3: Implement.** Explain to Ben: fetching was a script, this is the first place a model makes a judgment, and why Gemini Flash (free, fast, simple yes or no) fits.
- [ ] **Step 4: Run tests.** Expected: PASS.
- [ ] **Step 5: Live check.** `uv run python -m minivc.spotters.launches --print --classify` Expected: a shorter list with one line descriptions.
- [ ] **Step 6: Commit.** `git commit -m "feat: spotter classification with Gemini"`

---

### Task 7: Researcher agent

**Files:**
- Create: `src/minivc/prompts/researcher.md`, `src/minivc/researcher.py`
- Test: `tests/test_researcher.py`

**Interfaces:**
- Consumes: `LLM.complete("researcher", messages, tools=TOOLS)`, `Store.add_facts`, `Company`, `Lead`
- Produces: `@dataclass class ResearchResult: summary: str; facts: list[Fact]; steps: int; trace: list[dict]` where each trace entry is `{"step": int, "tool": str, "args": dict, "result_preview": str}` (preview is the first 300 characters of the tool result; the final answer is recorded with `tool` set to `"final"`). The pipeline saves it with `Store.save_trace(company.id, run_date, "researcher", result.trace)`. Lesson for Ben: Harmonic debugs Scout by reading full traces; this is the same habit.
- `TOOLS: list[dict]` declaring `exa_search(query: str, num_results: int = 5)` and `fetch_page(url: str)`
- `research(company: Company, leads: list[Lead], llm: LLM, tools: ToolRunner, max_steps: int = 8) -> ResearchResult`
- `class ToolRunner(Protocol): def run(self, name: str, args: dict) -> str`; `ExaToolRunner()` real implementation (page text truncated to 6,000 characters)

Final answer format, requested in the prompt: JSON `{"summary": str, "facts": [{"claim": str, "source_url": str, "source_date": "YYYY-MM-DD" | null}]}`. Facts cover what the company does, who is on the team (roles and what they built, never schools or demographics), and traction.

- [ ] **Step 1: Write the failing tests**

```python
def test_runs_tools_then_returns_facts(scripted_llm, fake_tools):
    scripted_llm.script = [tool_call("exa_search", {"query": "acme.ai"}), final_json(FACTS_WITH_URLS)]
    result = research(COMPANY, [LEAD], scripted_llm, fake_tools)
    assert fake_tools.calls == [("exa_search", {"query": "acme.ai"})]
    assert len(result.facts) == 2 and result.steps == 2
    assert [t["tool"] for t in result.trace] == ["exa_search", "final"]

def test_drops_facts_without_url(scripted_llm, fake_tools):
    scripted_llm.script = [final_json([{"claim": "raised money", "source_url": "", "source_date": None},
                                       {"claim": "3 engineers", "source_url": "https://acme.ai/team", "source_date": None}])]
    assert [f.claim for f in research(COMPANY, [LEAD], scripted_llm, fake_tools).facts] == ["3 engineers"]

def test_stops_at_max_steps(scripted_llm, fake_tools):
    scripted_llm.script = [tool_call("exa_search", {"query": "x"})] * 20
    result = research(COMPANY, [LEAD], scripted_llm, fake_tools, max_steps=8)
    assert result.steps == 8 and result.facts == []

def test_tool_error_is_reported_not_raised(scripted_llm, failing_tools):
    scripted_llm.script = [tool_call("fetch_page", {"url": "https://dead.link"}), final_json([])]
    assert research(COMPANY, [LEAD], scripted_llm, failing_tools).steps == 2
```

- [ ] **Step 2: Run to fail.** Expected: FAIL.
- [ ] **Step 3: Implement the agent loop.** Teaching focus: this is the first true agent (the model chooses its own next step); explain the loop, the step limit and why tool errors go back to the model as text.
- [ ] **Step 4: Run tests.** Expected: PASS.
- [ ] **Step 5: Live check.** `uv run python -m minivc.researcher --key <a real key from Task 6 output>` Expected: a summary and facts, each with a link Ben opens and checks.
- [ ] **Step 6: Commit.** `git commit -m "feat: researcher agent with cited facts"`

---

### Task 8: Scoring math and judge

**Files:**
- Create: `src/minivc/scoring.py`, `src/minivc/prompts/judge.md`, `src/minivc/judge.py`, `theses.md` (repo root; Ben writes 3 to 5 theses, each a `## Name` heading plus two or three plain English lines)
- Test: `tests/test_scoring.py`, `tests/test_judge.py`

**Interfaces:**
- Produces in `scoring`: `decayed(weight: float, seen_at: datetime, now: datetime) -> float` (`weight * 0.5 ** (age_days / HALF_LIFE_DAYS)`); `signal_strength(signals: list[Signal], now: datetime) -> float` (strongest decayed signal per source type, summed); `distinct_types(signals: list[Signal]) -> int`; `is_expired(last_signal_at: datetime, now: datetime) -> bool` (more than `WATCHLIST_EXPIRY_DAYS`)
- `final_tier(judge_tier: str, score: float, types: int) -> str`, rules in order: judge `"pass"` gives `"pass"`; `score >= HOT_MIN_SCORE` and `types >= MIN_TYPES_FOR_HOT` and judge `"hot"` gives `"hot"`; `score >= INTERESTING_MIN_SCORE` and judge in `{"hot", "interesting"}` gives `"interesting"`; otherwise `"watchlist"`
- `cap_hot(rows: list[dict], cap: int = HOT_CAP) -> list[dict]` (rows have `score` and `tier`; Hot beyond the top `cap` by score become `"interesting"`)
- Produces in `judge`: `@dataclass class Verdict: fit: int; tier: str; reason: str; cited_fact_ids: list[str]; thesis: str | None`
- `load_theses(path: Path = Path("theses.md")) -> dict[str, str]` (heading to description)
- `judge(company: Company, signals: list[Signal], facts: list[tuple[str, Fact]], theses: dict[str, str], llm: LLM) -> Verdict`; the prompt includes the theses and asks for the best matching thesis name or null; validates fit is 0 to 10, tier in `{"hot","interesting","watchlist","pass"}`, every cited ID exists in `facts`, thesis is a key of `theses` or null; on invalid output retries once with the error message, then returns `Verdict(0, "watchlist", "judge output invalid", [], None)`. `save_score` stores the thesis (add a `thesis` column to `scores` and a `thesis: str | None` parameter to `Store.save_score`)

`judge.md` includes one written example per tier, the instruction to ignore pedigree and demographics, and the instruction that scores of 7 or more are rare.

- [ ] **Step 1: Write the failing scoring tests**

```python
def test_decay_halves_every_30_days():
    assert decayed(2.0, NOW - timedelta(days=30), NOW) == pytest.approx(1.0)

def test_same_type_does_not_stack():
    sigs = [sig("launches", 1.0, NOW), sig("launches", 1.0, NOW)]
    assert signal_strength(sigs, NOW) == pytest.approx(1.0)

def test_different_types_stack():
    sigs = [sig("launches", 1.0, NOW), sig("talent", 3.0, NOW)]
    assert signal_strength(sigs, NOW) == pytest.approx(4.0)

@pytest.mark.parametrize("judge_tier,score,types,expected", [
    ("pass", 10.0, 3, "pass"), ("hot", 9.0, 1, "hot"), ("hot", 7.0, 1, "interesting"),
    ("interesting", 4.0, 1, "watchlist"), ("watchlist", 9.0, 2, "watchlist"),
])
def test_final_tier(judge_tier, score, types, expected):
    assert final_tier(judge_tier, score, types) == expected

def test_cap_hot_demotes_overflow():
    rows = [{"score": s, "tier": "hot"} for s in [9, 8, 10, 8.5, 9.5, 8.2]]
    assert sum(r["tier"] == "hot" for r in cap_hot(rows)) == 5
    assert min(rows, key=lambda r: r["score"])["tier"] == "interesting"

def test_expiry_after_90_days():
    assert is_expired(NOW - timedelta(days=91), NOW) and not is_expired(NOW - timedelta(days=89), NOW)
```

- [ ] **Step 2: Write the failing judge tests**

```python
def test_rejects_unknown_citation_then_retries(scripted_llm):
    scripted_llm.script = [judge_json(cited=["f-999"]), judge_json(cited=["f-1"])]
    v = judge(COMPANY, SIGNALS, [("f-1", FACT)], scripted_llm)
    assert v.cited_fact_ids == ["f-1"] and scripted_llm.calls == 2

def test_unknown_thesis_rejected_then_retried(scripted_llm):
    scripted_llm.script = [judge_json(thesis="Space mining"), judge_json(thesis="Healthcare billing AI")]
    v = judge(COMPANY, SIGNALS, [("f-1", FACT)], {"Healthcare billing AI": "..."}, scripted_llm)
    assert v.thesis == "Healthcare billing AI"

def test_two_invalid_outputs_fall_back_to_watchlist(scripted_llm):
    scripted_llm.script = [judge_json(fit=14), judge_json(fit=14)]
    assert judge(COMPANY, SIGNALS, [("f-1", FACT)], scripted_llm).tier == "watchlist"
```

- [ ] **Step 3: Run to fail.** Expected: FAIL.
- [ ] **Step 4: Implement.** Teaching focus: why the math is plain code (same input, same answer, free) and only the judgment uses a model.
- [ ] **Step 5: Run tests.** Expected: PASS.
- [ ] **Step 6: Commit.** `git commit -m "feat: scoring rules and judge"`

---

### Task 9: Scoreboard (Form D lead time)

**Files:**
- Create: `src/minivc/scoreboard.py`
- Test: `tests/test_scoreboard.py`, fixture `tests/fixtures/edgar_form_d.json`

**Interfaces:**
- Consumes: `Store.add_round`, `Company`
- Produces: `normalize_name(name: str) -> str` (lowercase, strip punctuation and the suffixes inc, llc, corp, co, ltd, labs, ai, technologies); `parse_form_d(payload: dict) -> list[dict]` (keys: entity_name, filed_at, url) from EDGAR full text search (`https://efts.sec.gov/LATEST/search-index?q="<name>"&forms=D`); `check_company(company: Company, client: httpx.Client, store: Store) -> int | None` returning lead time in days when a filing dated after `first_seen` matches by normalized name
- Requests send `User-Agent: "minivc research <GMAIL_ADDRESS>"` as SEC requires

- [ ] **Step 1: Write the failing tests**

```python
def test_normalize_name():
    assert normalize_name("Acme Labs, Inc.") == normalize_name("ACME") == "acme"

def test_lead_time_recorded_for_later_filing(store, edgar_transport):
    company = store.upsert_company("acme.ai", "Acme", NOW - timedelta(days=47))
    assert check_company(company, edgar_transport, store) == 47

def test_filing_before_first_seen_is_ignored(store, edgar_transport_old):
    company = store.upsert_company("acme.ai", "Acme", NOW)
    assert check_company(company, edgar_transport_old, store) is None
```

- [ ] **Step 2: Run to fail.** Expected: FAIL.
- [ ] **Step 3: Implement.** Explain to Ben what a Form D is and why it measures the system instead of finding companies.
- [ ] **Step 4: Run tests.** Expected: PASS.
- [ ] **Step 5: Commit.** `git commit -m "feat: Form D scoreboard with lead time"`

---

### Task 10: Emails (daily alert and Sunday roundup)

**Files:**
- Create: `src/minivc/feedback_links.py`, `src/minivc/emails.py`, `src/minivc/templates/` (plain HTML strings in Python are fine)
- Test: `tests/test_emails.py`

**Interfaces:**
- Produces: `feedback_url(company_id: str, decision: str, reason: str | None = None) -> str` building `{FEEDBACK_BASE_URL}?c=..&d=..&r=..&t=..` where `t` is the first 16 hex characters of HMAC SHA256 with `FEEDBACK_SECRET` over `f"{c}|{d}|{r or ''}"`
- `PASS_REASONS = ("team", "market", "stage", "not_real", "duplicate")`
- `render_daily(rows: list[dict]) -> tuple[str, str] | None` (subject and HTML; `None` when no Hot rows). Each row has company, score, tier, reason, facts (list of claim and URL), signals
- `render_weekly(top: list[dict], movers: list[dict], hit_rate: float | None, lead_wins: list[dict]) -> tuple[str, str]`
- `send_email(subject: str, html: str) -> None` via `smtplib.SMTP_SSL("smtp.gmail.com", 465)` to `GMAIL_ADDRESS`

Each company block shows name, link, one line description, tier, reason, cited facts with links, signals, and links for Meet, Watch, and Pass with each reason.

- [ ] **Step 1: Write the failing tests**

```python
def test_daily_returns_none_when_no_hot():
    assert render_daily([row(tier="interesting")]) is None

def test_daily_lists_hot_with_feedback_links():
    subject, html = render_daily([row(tier="hot", name="Acme")])
    assert "Acme" in subject or "1 Hot" in subject
    assert html.count("d=meet") == 1 and html.count("d=pass") == len(PASS_REASONS)

def test_every_fact_shows_its_link():
    _, html = render_daily([row(tier="hot", facts=[("3 engineers", "https://acme.ai/team")])])
    assert 'href="https://acme.ai/team"' in html

def test_feedback_token_is_stable_and_secret_dependent(monkeypatch):
    monkeypatch.setenv("FEEDBACK_SECRET", "a")
    first = feedback_url("c1", "meet")
    monkeypatch.setenv("FEEDBACK_SECRET", "b")
    assert feedback_url("c1", "meet") != first
```

- [ ] **Step 2: Run to fail.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run tests.** Expected: PASS.
- [ ] **Step 5: Live check.** `uv run python -m minivc.emails --test` sends a sample daily alert to Ben. Expected: email arrives, links visible (they work after Task 11).
- [ ] **Step 6: Commit.** `git commit -m "feat: daily alert and Sunday roundup emails"`

---

### Task 11: One click feedback endpoint

**Files:**
- Create: `supabase/functions/feedback/index.ts`
- Test: verification by browser and curl (Python side already tested in Task 10)

**Interfaces:**
- Consumes: the URL format and token rule from `feedback_url`
- Produces: `GET {FEEDBACK_BASE_URL}?c&d&r&t` recomputes the token with `FEEDBACK_SECRET`; valid requests insert a row into `decisions` (every click is a new row; the latest decision wins when read) and return a small HTML page "Saved: <decision> for <company key>"; invalid token returns 403 and writes nothing; `d` outside meet, watch, pass returns 400

- [ ] **Step 1: Install and link the Supabase CLI.** `brew install supabase/tap/supabase`, `supabase login`, `supabase link`. Explain what a serverless function is.
- [ ] **Step 2: Implement `index.ts`** with the Deno standard library HMAC and the Supabase JS client using the service role key from function secrets.
- [ ] **Step 3: Deploy.** `supabase secrets set FEEDBACK_SECRET=...` then `supabase functions deploy feedback --no-verify-jwt`. Put the function URL in `.env` as `FEEDBACK_BASE_URL`.
- [ ] **Step 4: Verify**
  - Click a Meet link from the Task 10 test email. Expected: "Saved" page, new row in `decisions`.
  - Click it again. Expected: a second row; `latest_decision` returns meet.
  - `curl -i "<url>?c=x&d=meet&t=bad"` Expected: `403`.
  - `curl -i "<valid url with d=maybe>"` Expected: `400`.
- [ ] **Step 5: Commit.** `git commit -m "feat: one click feedback endpoint"`

---

### Task 12: Daily and weekly pipeline, scheduled

**Files:**
- Create: `src/minivc/pipeline.py`, `.github/workflows/daily.yml`, `.github/workflows/weekly.yml`
- Test: `tests/test_pipeline.py`

**Interfaces:**
- Consumes: everything above
- Produces: `run_daily(store: Store, llm: LLM, sources: list[Callable[[datetime], list[Lead]]], tools: ToolRunner, http: httpx.Client, now: datetime, send: Callable[[str, str], None]) -> dict` returning counts (`leads`, `companies`, `researched`, `hot`, `errors`)
  1. run each source; a source that raises is logged in `errors` and skipped
  2. `classify_leads`, then `save_lead` each
  3. companies with a new signal this run and no latest decision of pass, up to `MAX_RESEARCH_PER_RUN`, ordered by signal strength: `research`, `add_facts`, `judge`, `final_tier`, `save_score`
  4. `cap_hot` over today's scores; `render_daily`; send only if not `None`
  5. `check_company` for every non expired company flagged in the last 180 days
  6. every model call is logged with `log_run`; `LLM` is built with `over_cap=lambda: store.month_spend(now) >= MONTHLY_CAP_USD`
- `run_weekly(store: Store, now: datetime, send: Callable[[str, str], None]) -> None`: top 15 to 20 non pass scores from the last 7 days by score, grouped by thesis (companies with no thesis last, under "Other"); movers are companies whose latest strength rose this week; hit rate is meet plus watch over companies shown that week (None when nothing was shown); lead wins from `rounds_since`
- `python -m minivc.pipeline daily|weekly` builds the real objects from env

Workflows: `daily.yml` cron `30 10 * * *` (5:30 AM Eastern in winter) and `weekly.yml` cron `0 13 * * 0`; both allow `workflow_dispatch`; Python via `astral-sh/setup-uv`; every key from `.env.example` passed from repository secrets.

- [ ] **Step 1: Write the failing tests**

```python
def test_failing_source_is_skipped(memory_store, fake_llm_all, sent):
    counts = run_daily(memory_store, fake_llm_all, [boom_source, good_source], fake_tools, http, NOW, sent.append_send)
    assert counts["errors"] == 1 and counts["leads"] > 0

def test_quiet_day_sends_nothing(memory_store, fake_llm_no_hot, sent):
    run_daily(memory_store, fake_llm_no_hot, [good_source], fake_tools, http, NOW, sent.append_send)
    assert sent.messages == []

def test_passed_company_not_researched_again(memory_store, fake_llm_all, sent):
    company = seed_company_with_decision(memory_store, "pass")
    counts = run_daily(memory_store, fake_llm_all, [source_returning(company.key)], fake_tools, http, NOW, sent.append_send)
    assert counts["researched"] == 0

def test_hot_capped_at_five_in_email(memory_store, fake_llm_all_hot, sent):
    run_daily(memory_store, fake_llm_all_hot, [source_with(8)], fake_tools, http, NOW, sent.append_send)
    assert sent.messages[0][1].count("d=meet") == 5

def test_weekly_hit_rate(memory_store, sent):
    seed_week(memory_store, shown=4, meet=1, watch=1)
    run_weekly(memory_store, NOW, sent.append_send)
    assert "50%" in sent.messages[0][1]
```

- [ ] **Step 2: Run to fail.** Expected: FAIL.
- [ ] **Step 3: Implement `pipeline.py`.**
- [ ] **Step 4: Run all tests.** `uv run pytest -v` Expected: all PASS.
- [ ] **Step 5: Live dry run.** `uv run python -m minivc.pipeline daily` Expected: printed counts; rows in Supabase; an email only if something scored Hot; `runs` table shows costs.
- [ ] **Step 6: Add GitHub secrets and workflows.** `gh secret set <NAME>` for each key (Ben types the values; they are never echoed). Push. Trigger with `gh workflow run daily.yml`, then `gh run watch`. Expected: green run.
- [ ] **Step 7: Commit and log.** `git commit -m "feat: daily and weekly pipeline on GitHub Actions"`. Ben writes the phase 1 to 5 summary in `LEARNING.md`, and records the first week's real cost from the `runs` table into `README.md`.

---

## After this plan

Run it for one to two weeks, then write plan 2: signal roles (possibility, team forming, confirmation) with Hot requiring a possibility signal plus one of the others, the departure rule (a departure alone never passes Watchlist), YC tracker, Talent (Specter), Stage, Hiring spotters, Reddit in Launches, raising `MIN_TYPES_FOR_HOT` to 2 once several source types are live, the 100 company test set, the model comparison across Claude, Gemini, OpenAI and open source, and the Friday review.
