from minivc.env import REQUIRED_KEYS, check_env


def test_required_keys_listed():
    assert set(REQUIRED_KEYS) == {
        "OPENROUTER_API_KEY", "GEMINI_API_KEY", "EXA_API_KEY",
        "SUPABASE_URL", "SUPABASE_SERVICE_KEY", "PRODUCT_HUNT_TOKEN",
        "GMAIL_ADDRESS", "GMAIL_APP_PASSWORD", "FEEDBACK_SECRET", "FEEDBACK_BASE_URL",
    }


def test_check_env_reports_missing_and_empty():
    result = check_env({"OPENROUTER_API_KEY": "x", "EXA_API_KEY": ""})
    assert result["OPENROUTER_API_KEY"] is True
    assert result["EXA_API_KEY"] is False
    assert result["GEMINI_API_KEY"] is False
