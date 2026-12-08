"""Shared test helpers. Fakes stand in for real model providers, so tests never touch the internet."""

import pytest

from minivc.llm import LLMResult


class FakeProvider:
    """Answers "ok" instantly for free. Set raise_next to make the next call fail once."""

    def __init__(self):
        self.raise_next: Exception | None = None
        self.calls: list[str] = []

    def complete(self, model, messages, tools=None, json_mode=False):
        self.calls.append(model)
        if self.raise_next is not None:
            error, self.raise_next = self.raise_next, None
            raise error
        return LLMResult(text="ok", model=model, input_tokens=1, output_tokens=1, cost_usd=0.0, tool_calls=[])


@pytest.fixture
def fake_providers():
    return {"gemini": FakeProvider(), "openrouter": FakeProvider()}
