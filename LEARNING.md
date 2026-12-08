# Learning log

Two to four lines after each phase, in my own words: what was built, what I learned, what confused me.

## Phase 1: Setup

- Built the project skeleton: installed the tools, created the GitHub repo, stored my API keys in `.env`, and wrote `env.py`, which checks that each key is filled in without showing it.
- Learned that tests are written first and fail on purpose, which proves they really check the code.
- Confused me: `.env` vs `env.py`. `.env` stores the keys and never goes to GitHub; `env.py` is code that checks them and does. Rule: code goes up, secrets never do.

## Task 2: Model gateway

- Built the gateway: plain code that picks a model for each job and reroutes once to a backup if the model is rate limited or the $10 monthly cap is reached.
- Learned to match model to job: cheap free models for high volume, simple yes/no work (spotters); Haiku for research; Sonnet for the judge, where quality matters most. Haiku costs about 20 times less than Sonnet.
- Saw a free model (Gemma) fail on day one, which is why every job has a backup and why model IDs live in one settings file.
- Confused me: the gateway isn't an AI model itself; it's our code choosing which model to call.

## Task 3: Clean up and new settings

- Brought the settings in line with the new plan: removed the Form D and Product Hunt leftovers, added the hunter model, target countries, quality points and daily work limits.
- Learned why limits matter on free tiers: a cap of 40 scope checks a day stops the day-one YC flood from using up free model requests, and a cap of 4 per source keeps a mix of sources in every email.
- Learned the difference between a feed (fixed steps written ahead of time, no AI) and a hunter agent (an AI with a goal and tools that decides its own searches).
- Confused me at first: why we'd remove working settings. The plan changed, and old names left in the code mislead later tasks.

## Task 4: Leads and company identity

- Built `leads.py`: one standard lead format every source uses, plus rules that recognize the same company written different ways (`www.acme.ai/about` and `acme.ai` both become `acme.ai`).
- Learned why platform sites like TechCrunch or Reddit never count as a company's domain: we match companies by domain, so two startups both tagged `techcrunch.com` would merge into one fake company.
- Learned that code checks every quote the AI gives us is really on the page, ignoring only style (capitals, curly quotes, dashes, spaces), because AI can invent quotes that sound real.
- Confused me at first: TechCrunch is a real website, just not the company's own one.
