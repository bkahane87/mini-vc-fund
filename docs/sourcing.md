# Sourcing Spec: First Check Companies

Updated Dec 8, 2026. This file replaces the "Signals in version 1" section of `docs/design.md` and is the source of truth for what the agents look for.

## Target

- Companies raising a pre-seed now, or that raised a pre-seed in the last 12 months
- Total raised at most $5M (`MAX_TOTAL_RAISED_USD`)
- US and Israel; any sector; Ben's theses weight fit
- Legit operating companies: a real team, a product or pilot, and at least one outside proof (investors, selective accelerator, customers, verified revenue, or open hiring)

## Not wanted

- Side projects, tutorials, open source with no company behind it
- Agencies, consultancies, dev shops, services businesses
- Investment funds, SPVs, real estate offerings
- Companies past about $5M raised, or at Series A and beyond
- Idea-only posts with no product, team or customers

## Every lead must answer two questions

1. **Timing:** are they raising now, or did they just take a first check?
2. **Quality:** is there linked evidence this could be a great company? (See Quality signals.)

## Sources

### A. Raising now

| Source | Exactly what we look for | Access | When |
|---|---|---|---|
| SEC Form D | New filings (not amendments) by operating companies. Offering between $100K and $5M. Amount sold below amount offered (round still open) or first sale in the last 90 days. Incorporated within the last 3 years. Industry not a pooled investment fund or real estate. | EDGAR daily index, free. User-Agent with contact email; stay under 10 requests a second. | Plan 1 |
| SEC Form C (crowdfunding) | Live Reg CF offerings (Wefunder, Republic, StartEngine). Tech or health only. Use the filing's revenue and employee numbers as evidence. Skip consumer retail (restaurants, breweries, salons). | EDGAR, free | Plan 1, last task |
| YC current batch | Companies in the current batch before Demo Day; Launch YC and Launch HN posts | yc-oss daily JSON, free | Plan 2 |
| Accelerator cohorts and demo days | Cohort announcements and demo day company lists: Techstars, a16z speedrun, Antler, Neo, Pear, Entrepreneur First, South Park Commons, AI Grant, HF0, 8200 EISP and other Israeli programs; university venture competitions (NYU, Columbia, Cornell Tech, YU) | Exa search | Plan 2 |
| NYC pitch nights | Luma events titled pitch night, demo night, founder showcase; the presenting companies | Exa search over Luma pages | Plan 2 |
| OpenVC investor deal flow | Ben signs up as an investor to receive pre-seed decks from founders actively raising | Manual, free | Optional |

### B. Just took a first check

| Source | Exactly what we look for | Access | When |
|---|---|---|---|
| Funding news | "Pre-seed" announcements in the last 7 days, round at most $5M: TechCrunch, press release wires, Geektime, CTech Startup Boarding Pass, VC Cafe weekly Firgun | Exa news search | Plan 2 |
| Investor posts | "Why we invested" posts and new portfolio entries at first-check funds (Hustle Fund, Precursor, Afore, Pear, Neo, 1517, Remagine, Fresh.Fund and similar) and active angels | Exa search | Plan 2 |
| Grants | SBIR and NSF awards (US); Israel Innovation Authority grants | SBIR.gov API, Exa | Plan 2 |

### C. Founders talking in public (Exa search over indexed pages; no Reddit or X API)

- **Reddit** (r/startups, r/SaaS, r/ycombinator, r/indiehackers, r/Entrepreneur, sector subs such as r/healthIT)
  - Post patterns: "closed our pre-seed", "raising our pre-seed", deck feedback for a live product, revenue milestones ("hit $10K MRR", "first paying customer", "first enterprise contract"), "we got into YC / Techstars"
  - Required: a company website in the post or profile
  - Skip: idea validation with no product, agencies, "I will build your MVP"
- **X** (only pages Exa has indexed)
  - Founders: "excited to announce our pre-seed", "out of stealth", "hiring our first engineer"
  - Investors: "thrilled to lead the pre-seed", "first check into"
- **LinkedIn public posts** (only pages Exa has indexed)
  - "starting something new", "day 1 at [stealth]", "we raised our pre-seed", "hiring a founding engineer"
- **Blogs, Substack, Medium**
  - Founder posts: "why I left X to start Y", building in public updates with real numbers
  - Company blog launch posts and changelogs

### D. Team formation (before the raise)

- Specter talent signals: new stealth or founder titles, departures from strong companies with a listed next role, group departures
- A departure alone never passes Watchlist
- Specter MCP, 100 free calls a day; Plan 2

### E. Directories to scan

| Directory | Use |
|---|---|
| Start-Up Nation Central Finder (Israel) | Pre-Funding and Pre-Seed stages, 10 or fewer employees, recently updated. No public API: search it through Exa; check its terms before any automation. |
| YC Work at a Startup | Early YC companies hiring founding roles |
| Wellfound | Startup profiles with stage and team size; reached through Exa search, never scraped |
| TrustMRR | Stripe-verified revenue; evidence, and discovery for companies with real MRR |
| Indie Hackers | Revenue posts; evidence only |
| BetaList | Pre-launch startups; counts only with another signal |
| Wefunder, Republic, StartEngine | Covered by Form C |

## Quality signals: what makes a company great

Every quality signal needs a source link. "Unknown" is allowed; guessing is not. School, gender and other demographics are never scored.

- **Team**
  - Founder market fit: worked inside the problem they are solving
  - Has built before: prior startup, early employee at a breakout company, shipped a product people used
  - At least one technical founder
  - Full-time team of 2 or more
- **Backers**
  - Named pre-seed funds or active angels
  - Selective accelerator
  - Grants
- **Traction ladder**
  - 0: idea or waitlist only
  - 1: product live
  - 2: real users (reviews, active community, pilots)
  - 3: paying customers (pricing page plus named customers or case studies)
  - 4: revenue (verified on TrustMRR or Form C, or credible ARR claims labeled "claimed")
- **Momentum**
  - Founding roles open on public job boards
  - Team growing
  - Traffic surge (Specter, plan 2)
  - Shipping often (changelog, release notes)
- **Market and timing**
  - Fits one of Ben's theses
  - Clear buyer with budget
  - A reason it works now that it could not before
- **Red flags**
  - No product 12 or more months after founding
  - Solo founder with no traction
  - Vague claims with no links
  - Services revenue presented as product revenue
  - Token sales

## Scoring changes

- Hot requires all three:
  - **In window:** raising now, or first check within the last 365 days
  - **Legit:** at least one of named investors or selective accelerator, traction level 3 or higher, open roles on a job board, Form C revenue above zero
  - **Fit:** judge's rubric score at or above the Hot threshold
- The judge scores each rubric criterion with cited fact IDs or "unknown"
- Ben writes `rubric.md` and `theses.md` before Task 8

## Budget

| Item | Cost |
|---|---|
| SEC EDGAR, yc-oss, job boards, SBIR | $0 |
| Exa | About $5 per 1,000 searches; the free $10 a month covers about 2,000, so budget about 60 a day across spotters |
| Specter | 100 free calls a day |
| Claude | About $5 a month (Haiku researcher, Sonnet judge, 10 companies a day) |

## Build order

- **Plan 1:** Live Raises (Form D, then Form C) end to end
- **Plan 2:** YC batch, then funding news and investor posts, then accelerators and demo days, then founder posts (Reddit, X, LinkedIn, blogs), then Specter talent, then directories and grants
