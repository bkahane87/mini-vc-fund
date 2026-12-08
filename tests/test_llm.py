import pytest

from minivc.config import MODELS
from minivc.llm import LLM, RateLimited

HI = [{"role": "user", "content": "hi"}]


def test_routes_task_to_first_choice(fake_providers):
    llm = LLM(fake_providers)
    assert llm.complete("judge", HI).model == MODELS["judge"][0]


def test_falls_back_on_rate_limit(fake_providers):
    fake_providers["gemini"].raise_next = RateLimited()
    result = LLM(fake_providers).complete("spotter", HI)
    assert result.model == MODELS["spotter"][1]


def test_over_cap_uses_backup_for_claude_tasks(fake_providers):
    result = LLM(fake_providers, over_cap=lambda: True).complete("researcher", HI)
    assert result.model == MODELS["researcher"][1]


def test_over_cap_leaves_free_tasks_alone(fake_providers):
    result = LLM(fake_providers, over_cap=lambda: True).complete("spotter", HI)
    assert result.model == MODELS["spotter"][0]


def test_backup_failure_raises(fake_providers):
    fake_providers["gemini"].raise_next = RateLimited()
    fake_providers["openrouter"].raise_next = RateLimited()
    with pytest.raises(RateLimited):
        LLM(fake_providers).complete("spotter", HI)


def test_unknown_task_raises(fake_providers):
    with pytest.raises(KeyError):
        LLM(fake_providers).complete("nope", [])
