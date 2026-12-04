# Learning log

Two to four lines after each phase, in my own words: what was built, what I learned, what confused me.

## Phase 1: Setup

- Built the project skeleton: installed the tools, created the GitHub repo, stored my API keys in `.env`, and wrote `env.py`, which checks that each key is filled in without showing it.
- Learned that tests are written first and fail on purpose, which proves they really check the code.
- Confused me: `.env` vs `env.py`. `.env` stores the keys and never goes to GitHub; `env.py` is code that checks them and does. Rule: code goes up, secrets never do.
