# Sourcing Spec: First Check Companies

Updated Dec 8, 2026 (second revision: Form D and Form C removed; agents hunt instead of one filing feed). This file replaces the "Signals in version 1" section of `docs/design.md` and is the source of truth for what the agents look for.

## Target

- Companies raising a pre-seed now, or that raised a pre-seed in the last 12 months
- Total raised at most $5M (`MAX_TOTAL_RAISED_USD`)
- US and Israel; any sector; Ben's theses weight fit
- Legit operating companies: a real team, a product or pilot, and at least one outside proof (investors, selective accelerator, customers, revenue, or open hiring)

## Not wanted

- Side projects, tutorials, open source with no company behind it
- Agencies, consultancies, dev shops, services businesses
- Investment funds, SPVs, real estate offerings
- Companies past about $5M raised, or at Series A and beyond
- Idea-only posts with no product, team or customers

## How companies get in

- Any one source is enough. A company does not need to be found twice.
- Every source writes leads in the same format to one shared pool.
- The same company found by two sources becomes one record with two signals, which raises its priority.
- Sources run independently. One failing never stops the others or the daily email.

## Two kinds of signals

| Kind | Question | Examples |
|---|---|---|
| Quality | Is this company good? | Paying customers, revenue, named backers, selective accelerator, hiring, founders who built before |
| Timing | Are they raising now or did they just raise? | Accelerator batch, raising post, pre-seed announced, founding roles open at a young company |

### Timing strength

- **Strong:** in a current accelerator batch or demo day within about 8 weeks; founder or investor says they are raising now; pre-seed announced in the last 90 days
- **Medium:** pre-seed announced 3 to 12 months ago; young company with founding roles open and no announced round
- **Weak:** website or product changes, social buzz with no money or hiring evidence
- A missing announcement is never evidence of no raise

### Tiers

- **Hot:** legit, strong quality, and strong or medium timing
- **Interesting:** legit with good quality, any timing
- **Watchlist:** promising but thin evidence or no timing yet; rechecked weekly (phase 2)
- **Pass:** out of scope or weak

## Sources

### Feeds (plain code, fixed lists)

| Source | What we take | Access | When |
|---|---|---|---|
| YC current batch | Active companies in the current batch, US or Israel locations | yc-oss JSON, free | Phase 1 |

### Hunter agents (AI with search tools, decide their own searches)

Each mission is one hunter run with its own goal. All search through Exa; no Reddit, X or LinkedIn APIs and no scraping.

| Mission | What it hunts | When |
|---|---|---|
| US pre-seed news | Pre-seed announcements in the last 7 days, round at most $5M: TechCrunch, press release wires, newsletters, local tech press (NYC especially) | Phase 1 |
| Israel pre-seed news | Geektime, CTech Startup Boarding Pass, VC Cafe Firgun, Israeli fund announcements | Phase 1 |
| Investor posts | "Why we invested" posts and new portfolio entries at first-check funds (Hustle Fund, Precursor, Afore, Pear, Neo, 1517, Remagine, Fresh.Fund and similar) and active angels | Phase 1 |
| Founder posts | Reddit, LinkedIn, X and blog posts that Exa has indexed: raising or closed posts, revenue milestones, first customers, "hiring our founding engineer", "out of stealth" | Phase 1 |
| Accelerator cohorts | Cohort announcements and demo day lists: Techstars, a16z speedrun, Antler, Neo, Pear, Entrepreneur First, South Park Commons, AI Grant, HF0, 8200 EISP and other Israeli programs; NYU, Columbia, Cornell Tech, YU venture competitions | Phase 1 |
| NYC pitch nights | Luma events titled pitch night, demo night, founder showcase; the presenting companies | Phase 2 |
| Talent | Stealth founders, departures from strong companies with a listed next role (Specter, 100 free calls a day) | Phase 2 |
| Directories and grants | Start-Up Nation Central Finder, YC Work at a Startup, Wellfound, TrustMRR, SBIR and NSF, Israel Innovation Authority | Phase 2 |

### Post patterns the founder posts mission looks for

- **Reddit** (r/startups, r/SaaS, r/ycombinator, r/indiehackers, r/Entrepreneur, sector subs such as r/healthIT): "closed our pre-seed", "raising our pre-seed", deck feedback for a live product, "hit $10K MRR", "first paying customer", "first enterprise contract", "we got into YC / Techstars". Requires a company website in the post or profile. Skip idea validation, agencies, "I will build your MVP".
- **X:** founders "excited to announce our pre-seed", "out of stealth", "hiring our first engineer"; investors "thrilled to lead the pre-seed", "first check into"
- **LinkedIn public posts:** "starting something new", "day 1 at [stealth]", "we raised our pre-seed", "hiring a founding engineer"
- **Blogs, Substack, Medium:** "why I left X to start Y", building in public updates with real numbers, launch posts and changelogs

## Quality signals: what makes a company great

Every quality signal needs a source link and a quote from that page. "Unknown" is allowed; guessing is not. School, gender and other demographics are never scored.

- **Team:** founder market fit (worked inside the problem); has built before (prior startup, early at a breakout company, shipped a product people used); at least one technical founder; full-time team of 2 or more
- **Backers:** named pre-seed funds or active angels; selective accelerator; grants
- **Traction ladder:** 0 idea or waitlist only; 1 product live; 2 real users (reviews, community, pilots); 3 paying customers (pricing page plus named customers or case studies); 4 revenue (verified on TrustMRR, or credible claims labeled "claimed")
- **Momentum:** founding roles open on public job boards; team growing; shipping often
- **Market and timing:** fits one of Ben's theses; clear buyer with budget; a reason it works now
- **Red flags:** no product 12 or more months after founding; solo founder with no traction; vague claims with no links; services revenue presented as product revenue; token sales
- Founder pedigree is one line among many, never a knockout

## Fact checking

- The researcher must attach a link and a quote to every claim
- Code opens each link and checks the quote is really on the page
- Claims that fail become "unknown"

## Budget

| Item | Cost |
|---|---|
| yc-oss, job boards, page fetches | $0 |
| Exa | Free monthly credit; capped at 60 searches a day across hunters and researcher |
| Gemini (hunters, scope check) | Free tier |
| Claude (researcher, judge) | Under the $10 a month cap; above it, jobs switch to the Gemini backup |

## Build order

- **Phase 1, working product:** YC feed, five hunter missions, merge, scope check, researcher, fact check, judge, daily email
- **Phase 2, tuning:** Meet/Watch/Pass feedback, test set and backtest, weekly watchlist recheck, Sunday roundup, NYC pitch nights, Talent, directories and grants, scoreboard
