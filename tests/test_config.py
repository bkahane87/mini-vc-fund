from minivc import config


def test_no_filing_settings_left():
    for name in ("PRESEED_OFFERING_MIN", "PRESEED_OFFERING_MAX", "RECENT_FIRST_SALE_DAYS", "WEIGHTS", "HOT_MIN_SCORE", "MIN_TYPES_FOR_HOT"):
        assert not hasattr(config, name)


def test_new_settings():
    assert config.COUNTRIES == ("US", "IL")
    assert config.MAX_TOTAL_RAISED_USD == 5_000_000
    assert config.EXA_DAILY_SEARCH_CAP == 60
    assert set(config.STRENGTH_POINTS) == {"strong", "medium", "weak"}
    assert "hunter" in config.MODELS
    assert config.HOT_QUALITY_MIN > config.INTERESTING_QUALITY_MIN > config.WATCH_QUALITY_MIN
    assert {"named_backers", "paying_customers", "revenue", "hiring", "selective_accelerator"} <= set(config.LEGIT_CHECKS)
    assert all(k in config.QUALITY_POINTS for k in config.LEGIT_CHECKS)
    assert config.MODELS["hunter"][0] == "gemini:gemini-3.5-flash-lite"
    assert config.MAX_SCOPE_CHECKS_PER_RUN == 40 and config.MAX_RESEARCH_PER_SOURCE == 4
    assert config.RESEARCHER_MAX_SEARCHES == 3 and config.SPOTTER_CALL_PAUSE_SECONDS == 4
