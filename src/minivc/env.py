"""Loads API keys from .env and reports which ones are set.

Never prints or logs a key's value, only its name.
Run `uv run python -m minivc.env` to check your keys.
"""

import os
from collections.abc import Mapping
from pathlib import Path

from dotenv import load_dotenv

# Every key the working product needs. The rest of the code reads key names from here.
REQUIRED_KEYS: tuple[str, ...] = (
    "OPENROUTER_API_KEY",
    "GEMINI_API_KEY",
    "EXA_API_KEY",
    "SUPABASE_URL",
    "SUPABASE_SERVICE_KEY",
    "GMAIL_ADDRESS",
    "GMAIL_APP_PASSWORD",
)

# Keys for phase 2 (Meet/Watch/Pass buttons). Reported, but not needed yet.
PHASE2_KEYS: tuple[str, ...] = (
    "FEEDBACK_SECRET",
    "FEEDBACK_BASE_URL",
)

# The project folder: env.py sits in src/minivc/, two levels below it.
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def check_env(env: Mapping[str, str], keys: tuple[str, ...] = REQUIRED_KEYS) -> dict[str, bool]:
    """For each key: True if it has a non-blank value, False otherwise."""
    return {key: bool(env.get(key, "").strip()) for key in keys}


def load_env() -> None:
    """Load .env from the project folder, if it exists.

    Keys already set (for example GitHub Actions secrets) are not overwritten.
    """
    load_dotenv(PROJECT_ROOT / ".env", override=False)


def main() -> None:
    load_env()
    for key, ok in check_env(os.environ).items():
        print(f"{key:<22} {'OK' if ok else 'MISSING'}")
    print("-- phase 2 (not needed yet)")
    for key, ok in check_env(os.environ, PHASE2_KEYS).items():
        print(f"{key:<22} {'OK' if ok else 'not set'}")


if __name__ == "__main__":
    main()
