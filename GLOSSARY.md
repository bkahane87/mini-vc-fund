# Glossary

Plain language definitions, added as each term comes up.

- **API:** a door one program opens for other programs, so they can ask it for data or work (for example, "give me today's Show HN posts")
- **API key:** a password for an API. It proves the request comes from you, and it's how the service counts and bills your usage. Lives only in `.env`
- **Homebrew:** an app store you use from the command line, for developer tools
- **git:** saves a history of every change to the code, so you can see what changed and undo mistakes
- **Repository (repo):** a project folder that git tracks. The copy on GitHub is the "remote", called `origin`
- **Commit:** one saved snapshot in git's history, with a short message saying what changed
- **Push:** upload new commits to GitHub
- **`.gitignore`:** the list of files git must never save, such as `.env`
- **`.env`:** the private file holding API keys. Never committed, never shared
- **`.env.example`:** the same key names with empty values, safe to share, so anyone knows what to fill in
- **gh:** GitHub's command line tool; creates repos and talks to GitHub without the website
- **uv:** installs Python and the project's packages, and runs the code
- **Package / library:** ready made code written by others that a project uses (for example `httpx` to fetch web pages)
- **Dependency:** a package the project needs. Listed in `pyproject.toml`, with exact versions pinned in `uv.lock`
- **Virtual environment (`.venv`):** a private folder of packages for this project only, so projects don't interfere with each other
- **`pyproject.toml`:** the project's ID card: name, Python version, dependencies
- **Module:** one Python file you can import, such as `minivc.env`
- **Function:** a named piece of code that takes inputs and returns a result, such as `check_env`
- **Environment variable:** a named setting a running program can read, such as `GEMINI_API_KEY`. `.env` is loaded into these
- **Test:** a small program that checks other code does what it promises. Run with `uv run pytest`
- **Test driven development (TDD):** write the test first, watch it fail, then write the code that makes it pass
- **OpenRouter:** one account and key that reaches many models (Claude, GPT, open source)
- **Secret (`FEEDBACK_SECRET`):** a random value only our system knows, used to sign the one click links so nobody can fake a click
