# Mini VC Fund: Sourcing Agents

A team of AI agents that looks for pre seed, seed and Series A startups in the US and Israel before they raise. Every company comes with the signals found, source links and the reasoning behind its ranking.

Built in Python with Claude Code. Agents reach Claude, Gemini and open source models through OpenRouter and Google AI Studio, store results in Supabase, and run daily on GitHub Actions.

Status: early build (phase 1 of 9). Design: [docs/design.md](docs/design.md). Plan: [docs/plans/](docs/plans/).

## Run it

```bash
uv sync
cp .env.example .env   # then fill in your own keys
uv run python -m minivc.env   # shows which keys are set
uv run pytest
```
