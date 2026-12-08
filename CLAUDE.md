# Mini VC Fund

A personal multi agent system that finds pre seed, seed and Series A startups before they raise, researches them with cited sources, scores them, and emails Ben the best ones. Built by Ben Kahane to learn Claude Code and agentic AI.

- Design: `docs/design.md` (its signals section is replaced by `docs/sourcing.md`)
- What the agents look for: `docs/sourcing.md`
- Current build plan: `docs/plans/2026-12-08-working-product.md`, which supersedes both older plans from Task 3 onward

## Who you are working with

Ben is not technical. He is learning by building this. Teaching matters as much as finishing.

## Teaching Protocol (every task follows this loop)

1. **Before building:** explain in plain language what the task builds, why it exists in the design, and what will happen when it runs. Define every new term and add it to `GLOSSARY.md`.
2. **Model choices:** whenever a task picks an AI model, say why (cost, quality, what would change the pick).
3. **Commands:** before every command, say in one line what it does. Wait for Ben's approval. Run installs, tests and git yourself; Ben approves.
4. **After building:** walk through each file you wrote in plain language. Then ask Ben to explain back, in one or two sentences, what it does. Do not start the next task until he can.
5. **Log:** Ben writes two to four lines in `LEARNING.md`: what was built, what he learned, what confused him.
6. **One task at a time.** Follow the plan task by task, step by step. Stop at the end of each task.

## Rules

- Never print, echo or log API keys or passwords. Never ask Ben to paste a key into the chat; he types keys into `.env` himself.
- Never commit `.env`. Check `.gitignore` before every commit.
- No LinkedIn or X scraping or APIs. Reddit, LinkedIn and X content only as public pages returned by Exa search. Store only public professional information.
- Tests never call the internet; use fixtures and fakes.
- Keep explanations short and plain. Lead with what matters.
