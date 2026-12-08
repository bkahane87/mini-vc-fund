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
