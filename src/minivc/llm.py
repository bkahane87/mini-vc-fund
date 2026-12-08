"""The gateway every agent uses to reach a model.

An agent says which job it is doing ("judge"); the gateway picks the model from config.MODELS,
switches to the backup on a rate limit or when the monthly cap is reached, and returns the
answer with the model used, tokens and cost.

Messages and tools use the OpenAI chat format everywhere; the Gemini adapter translates.
Run `uv run python -m minivc.llm` for a live ping of every model (costs a fraction of a cent).
"""

import json
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Protocol

from minivc.config import MODELS


@dataclass
class LLMResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    tool_calls: list[dict] = field(default_factory=list)  # each: {"id", "name", "arguments": dict}


class RateLimited(Exception):
    """The provider said "too many requests" (HTTP 429 / RESOURCE_EXHAUSTED)."""


class Provider(Protocol):
    def complete(self, model: str, messages: list[dict], tools: list[dict] | None, json_mode: bool) -> LLMResult: ...


def is_paid(model: str) -> bool:
    """Paid models are the ones the monthly cap protects: OpenRouter models that are not :free."""
    return model.startswith("openrouter:") and not model.endswith(":free")


class LLM:
    def __init__(self, providers: dict[str, Provider], over_cap: Callable[[], bool] = lambda: False):
        self.providers = providers
        self.over_cap = over_cap

    def complete(self, task: str, messages: list[dict], tools: list[dict] | None = None, json_mode: bool = False) -> LLMResult:
        first, backup = MODELS[task]  # unknown task -> KeyError
        if is_paid(first) and self.over_cap():
            return self.call_model(backup, messages, tools, json_mode)
        try:
            return self.call_model(first, messages, tools, json_mode)
        except RateLimited:
            # Fall back once. If the backup also fails, the error goes up to the caller.
            return self.call_model(backup, messages, tools, json_mode)

    def call_model(self, model: str, messages: list[dict], tools: list[dict] | None = None, json_mode: bool = False) -> LLMResult:
        prefix, model_id = model.split(":", 1)
        result = self.providers[prefix].complete(model_id, messages, tools, json_mode)
        result.model = model
        return result


class OpenRouterProvider:
    """Claude, OpenAI and open source models through OpenRouter's OpenAI-compatible API."""

    def __init__(self, api_key: str | None = None):
        import openai

        self._openai = openai
        self.client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key or os.environ["OPENROUTER_API_KEY"],
        )

    def complete(self, model, messages, tools=None, json_mode=False):
        kwargs: dict = {"model": model, "messages": messages}
        if tools:
            kwargs["tools"] = tools
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        try:
            r = self.client.chat.completions.create(**kwargs)
        except self._openai.RateLimitError as e:
            raise RateLimited(str(e)) from e
        msg = r.choices[0].message
        tool_calls = [
            {"id": tc.id, "name": tc.function.name, "arguments": json.loads(tc.function.arguments or "{}")}
            for tc in (msg.tool_calls or [])
        ]
        usage = r.usage
        # OpenRouter always adds the dollar cost to usage; the openai library keeps it as an extra field.
        cost = getattr(usage, "cost", None) or (getattr(usage, "model_extra", None) or {}).get("cost") or 0.0
        return LLMResult(
            text=msg.content or "",
            model=model,
            input_tokens=usage.prompt_tokens if usage else 0,
            output_tokens=usage.completion_tokens if usage else 0,
            cost_usd=float(cost),
            tool_calls=tool_calls,
        )


class GeminiProvider:
    """Gemini directly through Google AI Studio (free tier)."""

    def __init__(self, api_key: str | None = None):
        from google import genai

        self.client = genai.Client(api_key=api_key or os.environ["GEMINI_API_KEY"])

    def complete(self, model, messages, tools=None, json_mode=False):
        from google.genai import errors, types

        system, contents = _to_gemini(messages, types)
        config = types.GenerateContentConfig(
            system_instruction=system or None,
            tools=[types.Tool(function_declarations=[_to_gemini_tool(t, types) for t in tools])] if tools else None,
            response_mime_type="application/json" if json_mode else None,
        )
        try:
            r = self.client.models.generate_content(model=model, contents=contents, config=config)
        except errors.APIError as e:
            if e.code == 429 or e.status == "RESOURCE_EXHAUSTED":
                raise RateLimited(str(e)) from e
            raise
        tool_calls = [
            {"id": fc.id or f"call_{i}", "name": fc.name, "arguments": dict(fc.args or {})}
            for i, fc in enumerate(r.function_calls or [])
        ]
        um = r.usage_metadata
        return LLMResult(
            text=(r.text or "") if not tool_calls else "",
            model=model,
            input_tokens=(um.prompt_token_count or 0) if um else 0,
            output_tokens=((um.candidates_token_count or 0) + (um.thoughts_token_count or 0)) if um else 0,
            cost_usd=0.0,  # free tier. If we move to Google's paid tier, add prices here.
            tool_calls=tool_calls,
        )


def _to_gemini(messages: list[dict], types) -> tuple[str, list]:
    """Translate OpenAI style messages into Gemini's (system text, contents)."""
    system_parts, contents, tool_names = [], [], {}
    for m in messages:
        role = m["role"]
        if role == "system":
            system_parts.append(m["content"])
        elif role == "user":
            contents.append(types.Content(role="user", parts=[types.Part.from_text(text=m["content"])]))
        elif role == "assistant":
            parts = [types.Part.from_text(text=m["content"])] if m.get("content") else []
            for tc in m.get("tool_calls") or []:
                tool_names[tc["id"]] = tc["function"]["name"]
                parts.append(types.Part.from_function_call(name=tc["function"]["name"], args=json.loads(tc["function"]["arguments"] or "{}")))
            contents.append(types.Content(role="model", parts=parts))
        elif role == "tool":
            name = tool_names.get(m.get("tool_call_id"), "tool")
            contents.append(types.Content(role="user", parts=[types.Part.from_function_response(name=name, response={"result": m["content"]})]))
    return "\n\n".join(system_parts), contents


def _to_gemini_tool(tool: dict, types):
    f = tool["function"]
    return types.FunctionDeclaration(name=f["name"], description=f.get("description", ""), parameters_json_schema=f.get("parameters"))


def main() -> None:
    """Live ping: one tiny request to every model in config.MODELS, printing tokens and cost."""
    from minivc.env import load_env

    load_env()
    llm = LLM({"gemini": GeminiProvider(), "openrouter": OpenRouterProvider()})
    ping = [{"role": "user", "content": "Reply with one word: ready"}]
    seen = set()
    for task, (first, backup) in MODELS.items():
        for role, model in (("first", first), ("backup", backup)):
            if model in seen:  # researcher and judge share models; don't spend twice
                print(f"{task:<10} {role:<6} {model:<45} (same as above)")
                continue
            seen.add(model)
            try:
                r = llm.call_model(model, ping)
                print(f"{task:<10} {role:<6} {model:<45} {r.text.strip()[:20]!r:<12} in {r.input_tokens:>4}  out {r.output_tokens:>4}  ${r.cost_usd:.6f}")
            except Exception as e:  # show the problem, keep pinging the rest
                print(f"{task:<10} {role:<6} {model:<45} FAILED: {type(e).__name__}: {str(e)[:120]}")


if __name__ == "__main__":
    main()
