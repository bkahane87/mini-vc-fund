# Mini VC Fund: Sourcing Agents Design

Nov 19, 2026 · @ben · Status: draft for review

## Why

- Learn Claude Code and agentic AI by building something real, not a tutorial
- Use open source models alongside Claude and understand when each fits
- Produce a portfolio project that holds up with three audiences: VC firms, AI startups, technical reviewers
- Use it for real sourcing, so the interview story is "my agents found companies I took calls with"

## What it is

- A team of agents that finds pre seed, seed and Series A startups before they raise
- Ben gets a short daily alert only when a company scores Hot (at most 5, nothing on quiet days), plus a Sunday roundup
- Every company comes with the signals found, source links and the reasoning
- Ben decides with one click: Meet, Watch, or Pass with a reason; outreach for queued companies comes in a later phase
- First piece of a larger "mini VC fund": CRM, events agent and outreach agent come after sourcing works

## Goals

- Find companies before a round is announced, any sector, any valuation
- Geography: US and Israel; virtual demo days from either, in person events in New York only
- Combine many public signals and rank companies higher when signals from different source types stack
- Explain every ranking in plain language, with a source link for every fact
- Run daily without Ben touching it
- Get better over time from Ben's decisions
- Measure results with numbers: lead time before a round, share of shown companies Ben marks Meet or Watch, cost per lead
- Compare Claude, Gemini, OpenAI and open source models on the same jobs
- Ben understands every part well enough to explain it in an interview

## Non goals (for now)

- CRM, events agent, outreach agent (next projects, built on the same database)
- Sending any email to founders
- Paid data subscriptions
- A web interface; the daily email is the interface

## Anti goals (failure even if it works)

- Ben can't explain how it works or why it ranked a company
- Scraping LinkedIn or any site against its terms
- Scoring founders on pedigree or demographics (school, gender, ethnicity) instead of what they are doing
- Sending messages to founders without Ben's approval
- Publishing founders' personal data in a public repo

## Constraints

- Ben is not technical; every step is explained before it is built
- Ben runs Claude Code himself on his Mac and does the typing
- Budget as close to free as possible: free tiers only, hard spending cap on model usage
- LinkedIn reached only through compliant routes (Exa search, Specter), never scraped
- No X (Twitter): its API has no free tier (about $0.005 per post read), so it is out for now

## Approaches considered

- **A. Everything inside Claude Code (subagents, skills, MCP):** fastest start and deepest Claude Code practice, but tied to Claude, so the open source comparison is weak
- **B. Small Python agent system built with Claude Code (picked):** Claude Code is the builder and teacher; agents are Python programs that reach any model through OpenRouter, run daily on GitHub Actions, and store results in Supabase. Covers all three audiences and reuses tools Ben already knows
- **C. No code tool (n8n):** easiest, but teaches the least about agents and reads weakest to technical reviewers
- **Why B:** the only option that delivers Claude Code skill, open source model use, and an architecture a technical reviewer respects. Agents start in plain Python so Ben sees exactly what an agent is; a framework such as LangGraph is added only if the system outgrows plain code

## Prior art: Harmonic

- Startup database (35M+ companies) with an AI agent, Scout; funds use saved searches that alert on new matches
- Stealth detection combines employment signals (possibility), network and hiring signals (team forming) and footprint signals (confirmation); any one alone is too noisy
- Scout's first version was a rigid pipeline that failed outside predefined workflows; the rebuild is one frontier model with tools and reached 4x week four retention
- Debugs agents by reading full traces
- **Copied here:** signal roles, the departure rule, saved theses, researcher traces, and research context attached to every alert
- **Not copied:** database scale; this system is a narrow, thesis driven radar with judgment

## How it works

1. **Spotters** (one per source type) find raw leads: a person or company plus the signal seen
2. **Matching** ties each lead to the company's web domain, so the same company found by several spotters becomes one record
3. **Database** (Supabase) keeps every company, each signal with its first seen and last confirmed dates, and every decision Ben makes
4. **Researcher** cross checks promising leads on other sites and saves every fact with its source link and date
5. **Judge** scores each company, places it in a tier (Hot, Interesting, Watchlist, Pass), and explains why using only cited facts
6. **Delivery:** Hot companies go out in a daily alert; everything else waits for the Sunday roundup or sits on the watchlist
7. **Ben decides** with one click per company: Meet, Watch, or Pass with a reason
8. **Scoreboard** watches Form D filings and funding news; when a flagged company raises, it records how many days early it was flagged
9. **Friday review:** the judge reads the week's decisions and proposes scoring changes; Ben approves or rejects them

Terms:

- **Spotter:** a small agent that watches one source type and reports anything that looks like a company forming
- **Researcher:** an agent that uses web search tools on its own to fill in what the company does, who is on the team, and any traction, with a link for every fact
- **Judge:** an agent that applies Ben's scoring rules, assigns a tier and explains it
- **Scoreboard:** the part that checks whether flagged companies went on to raise, and when
- **Watchlist:** companies with one signal, tracked until more signals stack or they expire
- **Lead time:** days between the first flag and the company's announced round

## Signals in version 1

Ten spotters on free sources, ranked by how early and how reliable their signal is. Version 1 launches with the top five. The rest are added one at a time, each only after the earlier ones' yield (useful leads per week) is measured.

| Rank | Spotter | Watches for | Sources | When |
| --- | --- | --- | --- | --- |
| 1 | Talent | Stealth or founder titles, departures from AI labs and big tech, group departures, new EIRs at VC firms, founders 1 to 2 years past an acquisition | Specter MCP (100 free calls a day), Exa people search | Version 1 |
| 2 | Stage | Demo days and accelerator cohorts (Techstars, a16z speedrun, Neo, Israeli accelerators), founder fellowships (South Park Commons, Z Fellows, Thiel, Entrepreneur First), pitch competitions, New York event speaker lists | Exa search, Luma public pages | Version 1 |
| 3 | YC tracker | Companies early in a YC batch, before Demo Day; YC companies 12 to 18 months past their seed that are hiring and shipping fast (on the path to a Series A) | YC public company directory, YC launch posts | Version 1 |
| 4 | Hiring | Founding engineer posts at tiny companies, Hacker News Who's Hiring threads | Exa search over YC Work at a Startup, Wellfound, Ashby and Greenhouse boards; Hacker News API | Version 1 |
| 5 | Launches | Show HN posts, Product Hunt launches and upcoming pages, founder posts on Reddit | Hacker News API, Product Hunt API, Reddit API | Version 1 (built first) |
| 6 | Builders | New GitHub organizations from experienced engineers, fast star growth, open source projects adding pricing, small teams trending on Hugging Face | GitHub API, Hugging Face API | Next |
| 7 | Building in public | Founders writing about what they are building on Substack and personal sites | Exa search | Later |
| 8 | Paper trail extras | New trademarks, SBIR and NSF grants | USPTO, SBIR.gov | Later |
| 9 | Research | arXiv papers with clear commercial use whose authors start a company | arXiv API, Exa | Only if gaps remain |
| 10 | Apps | New apps climbing App Store and Chrome Web Store charts | Apple public chart feeds, Exa | Only if gaps remain |

Form D is not a spotter: it is filed after a company raises, so it powers the scoreboard instead. Possible later additions: Israeli company registry filings, Devpost hackathon winners, Discord community growth. X signals only if the budget changes.

## Scoring

- **Score = Fit × Signal strength**
- **Fit (0 to 10):** stage, geography, sector, match to Ben's theses, and what the founders are building and shipping
- **Theses:** Ben writes 3 to 5 investment theses in plain English (for example, AI tools for healthcare billing). The judge scores Fit against them and names the best match; the Sunday roundup groups companies by thesis
- **Signal strength:** sum of weighted signals; only signals from different source types count toward stacking. Starting weights, tuned later: stealth founder from a strong company 3, demo day or accelerator cohort 2, founding engineer post 2, launch traction 1, GitHub or Hugging Face traction 1
- **Signal roles (from plan 2):** every signal is tagged possibility (a departure, a stealth title), team forming (hiring, co-founders joining) or confirmation (domain, incorporation, launch). Hot needs a possibility signal plus team forming or confirmation
- **Departure rule:** a departure with no listed next role never passes Watchlist on its own, since sabbaticals and ordinary job moves are common false positives
- **Time decay:** each signal loses half its weight every 30 days
- **Tiers:** Hot (daily alert), Interesting (Sunday roundup), Watchlist (tracked), Pass. The judge prompt includes written examples of each tier so scores do not bunch up at the high end
- **Watchlist:** a single signal company stays 90 days; a second independent signal moves it up; no new signal in 90 days drops it
- **Citations:** the judge scores only facts that carry a source link, and lists them
- Judge ignores school, gender and other pedigree or demographic traits
- Two or three sentences per company: what it is, which signals hit, which thesis it fits, why it sits in its tier

## Models per agent (starting picks, to be tested)

| Agent | Job | First choice | Backup | Why |
| --- | --- | --- | --- | --- |
| Spotters | Read lots of text, flag likely companies | Gemini Flash (free tier) | Free open source model on OpenRouter (Gemma 4, Nemotron, Qwen) | High volume, simple judgment, free |
| Matching | Tie leads to company domains, merge duplicates | Gemini Flash Lite | Free open source model | Simple and repetitive |
| Researcher | Search the web on its own, build a profile with source links | Claude Sonnet 5.5 | Gemini Flash | Reliable tool use over many steps; runs only on leads that pass the first filter |
| Judge | Apply rules, assign a tier, explain | Claude Sonnet 5.5 | Gemini Flash | Judgment and explanation quality matter most |
| Digest | Format the emails | Gemini Flash | Free open source model | Simple writing task |

- Two connections: OpenRouter (Claude, OpenAI, open source) and Google AI Studio (Gemini free tier)
- Every agent has a first choice and a backup, since free models rotate in and out
- OpenAI GPT models run only in the comparison against the test set, not in the daily pipeline
- Picks change once the comparison produces numbers

## Measuring quality (the interview story)

- **Test set:** about 100 companies, some that later raised and some clear passes, rerun after every prompt or scoring change
- **Lead time:** days between first flag and a Form D or announced round, recorded automatically by the scoreboard
- **Hit rate:** share of companies shown that Ben marks Meet or Watch, reviewed monthly to tune the Hot threshold
- **Cost per lead** and per month, logged on every run
- **Model comparison:** each agent's job runs on Claude, Gemini, OpenAI and open source models against the test set, measuring agreement with Ben, cost and speed; results go in the README as a short table

## Data

- Supabase (free tier) holds companies, people, signals, facts with source links, scores, and Ben's decisions with reasons
- The company's web domain is the ID that ties everything together
- Each signal stores first seen and last confirmed dates
- **Researcher traces:** every search and page the researcher read is saved per run, for debugging and review
- The decision log, including passes and reasons, is the system's most valuable data
- The same database becomes the base of the CRM later
- Only public professional information is stored
- Code repo is public on GitHub for the portfolio; data and API keys stay private

## Running and delivery

- GitHub Actions runs the pipeline every morning, the same pattern as the newsletter agent
- **Daily alert:** only Hot companies, at most 5, nothing sent on quiet days
- **Sunday roundup:** top 15 to 20 of the week, watchlist companies that gained a signal, the week's hit rate and any lead time wins
- One click links in every email: Meet, Watch, or Pass with a reason (team, market, stage, not real, duplicate)
- Target workload: 20 to 25 companies a week, about 2 to 3 hours
- Every run logs what each agent did and what it cost

## Teaching approach

- Before each step, Claude explains what is about to be built, why, and what will happen when it runs
- Ben types the commands and prompts in Claude Code himself
- After each step, Claude explains the code in plain language; Ben explains it back in a sentence or two before moving on
- Every model choice comes with the reasoning: cost, quality, and what would change the pick
- Ben keeps a short learning log in the repo after each phase, which doubles as interview prep
- A running glossary of terms (API, agent, tool call, token, eval, and so on) lives in the repo

## Build phases

Each phase is one lesson and ends with something that works.

1. **Setup:** Claude Code on the Mac, GitHub repo, accounts and API keys (OpenRouter, Google AI Studio, Exa, Specter, Supabase). Lesson: what an API and an API key are, how a repo works
2. **First spotter:** the Launches spotter prints today's Show HN and Product Hunt leads. Lesson: the difference between a script and an agent, what a tool call is
3. **Database and matching:** leads saved to Supabase, matched to a company domain, duplicates merged. Lesson: tables, IDs, and why agents need memory
4. **Researcher:** cross checks leads with web search and saves facts with source links. Lesson: agents that choose their own steps, and how to keep them honest
5. **Judge, scoreboard and delivery:** scoring and tiers, Form D scoreboard, daily alert and Sunday roundup, one click feedback, daily schedule on GitHub Actions. Lesson: prompts as rules, feedback loops, scheduling, measuring cost
6. **Top five complete:** YC tracker, Talent, Stage, Hiring. Lesson: running agents side by side, signal stacking
7. **Test set and model comparison:** build the 100 company test set, run the comparison, start the Friday review. Lesson: evals, and choosing models with evidence
8. **More spotters by measured yield:** Builders first, the rest only if they fill gaps
9. **Portfolio polish:** README, architecture diagram, results table, learning log, short demo video

## Cost estimate

| Item | Monthly |
| --- | --- |
| Exa | $0 (free $10 credit each month) |
| Specter MCP | $0 (100 free calls a day) |
| Hacker News, GitHub, Product Hunt, Reddit, YC directory | $0 |
| Supabase, GitHub Actions | $0 on free tiers |
| Gemini through Google AI Studio | $0 on the free tier |
| Open source models through OpenRouter | $0 on free models; a one time $10 credit raises the daily limit from 50 to 1,000 requests |
| Claude through OpenRouter | Target under $10 with a hard cap; runs only on leads that pass the first filter |
| OpenAI comparison runs | A few dollars total, not monthly |
| Claude Code | Subscription needed (set up in phase 1) |

## Time estimate

Hours include learning time, since Ben types and explains back each step.

| Phase | Hours |
| --- | --- |
| 1. Setup | 2 to 3 |
| 2. First spotter | 2 to 3 |
| 3. Database and matching | 2 to 4 |
| 4. Researcher | 3 to 5 |
| 5. Judge, scoreboard, delivery, feedback | 5 to 7 |
| **First working version: daily alert from one source** | **14 to 22** |
| 6. Four more spotters | 5 to 8 |
| **Useful for real sourcing** | **19 to 30** |
| 7. Test set, model comparison, Friday review (plus about 2 hours labeling) | 4 to 6 |
| 9. Portfolio polish | 3 to 5 |
| **Portfolio ready** | **26 to 41** |
| 8. Each later spotter, as needed | 1 to 2 each |

Why this avoids a slow, weak build:

- Every phase ends with something running, so progress is visible each session
- Ben's labels measure quality with numbers instead of gut feel
- One source works end to end before adding more, so problems surface early
- Each spotter is separate, so a weak one is fixed or dropped without touching the rest

## Risks

- **Noise:** start with five spotters, measure each one's yield, use tiers and a Hot threshold
- **Scores bunching high:** written tier examples in the judge prompt, monthly threshold tuning
- **Made up facts:** source link rule; uncited facts are ignored
- **Duplicates:** company domain as the ID, merge step
- **Stale watchlist:** 30 day half life, 90 day expiry
- **Free tiers change:** spotters are separate and swappable
- **Cost creep:** open models do the first pass, Claude only on survivors, OpenRouter spending cap, stay within Specter's 100 free calls a day
- **Agent loops:** the system ignores its own messages
- **Bias toward pedigree:** score what founders build and ship; check who gets filtered out
- **Ben stops reading:** short emails, one click feedback, weekly rhythm

## Decided by Ben

- Approach B
- Sourcing first; CRM after
- Stages: pre seed, seed, Series A; any sector; no valuation limit
- Goal is finding companies before they raise
- Ben makes the final call on companies; agents handle follow up outreach for the rest (later phase)
- Teaching mode throughout: models and code explained at every step
- Budget as close to free as possible; no X
- Geography: US and Israel; in person events New York only
- Start from the beginning, including setup
- More than five sources over time
- Score threshold with a small daily cap instead of 10 a day, plus a Sunday roundup
- Add a YC tracker
- Version 1 spotters: Talent, Stage, YC tracker, Hiring, Launches; Form D runs as the scoreboard

## Claude's calls (Ben can change any)

- Tiers, watchlist rules, scoring formula and starting weights
- One click feedback and the Friday review
- Company domain as the ID; source link rule
- Lead time scoreboard using Form D and funding news
- 100 company test set
- Build order: Launches first because it is the easiest to learn on
- Model lineup: Gemini for high volume reading, Claude for research and judging, open source as backup, OpenAI in comparisons only; every agent has a backup model
- Supabase for storage, GitHub Actions for scheduling, OpenRouter for model access
- Public code repo, private data
- Scoring excludes pedigree and demographics
- Learning log and glossary in the repo

## Left to the build

- Exact point values and thresholds, tuned with Ben's labels
- Exact prompts for each agent
- Database table layout
- Email format details
