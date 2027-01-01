"""Retry and error-reason behaviour of LiteLLMClient, without network calls."""

import asyncio

import litellm
import pytest
from litellm.exceptions import MidStreamFallbackError

from app.ai import llm
from app.core.config import get_settings


class ProviderError(Exception):
    def __init__(self, status_code):
        super().__init__(f"status {status_code}")
        self.status_code = status_code


@pytest.fixture
def run(monkeypatch):
    """Run one chat call. ``outcomes`` is an HTTP status per attempt, or text for a success."""
    monkeypatch.setattr(llm, "BUSY_RETRY_DELAYS", (0.001,))
    monkeypatch.setattr(get_settings(), "gemini_api_key", "test")
    monkeypatch.setattr(get_settings(), "llm_model", "gemini/a")
    monkeypatch.setattr(get_settings(), "llm_fallback_models", ["gemini/b"])

    def _run(outcomes):
        outcomes, tried = list(outcomes), []

        async def fake(model, **kwargs):
            tried.append(model[-1])
            outcome = outcomes.pop(0)

            async def chunks():
                if isinstance(outcome, int):
                    error = ProviderError(outcome)
                    raise MidStreamFallbackError("x", model, "gemini", original_exception=error)
                yield litellm.ModelResponseStream(
                    choices=[{"index": 0, "delta": {"role": "assistant", "content": outcome}, "finish_reason": None}]
                )
                yield litellm.ModelResponseStream(choices=[{"index": 0, "delta": {}, "finish_reason": "stop"}])

            return chunks()

        monkeypatch.setattr(litellm, "acompletion", fake)

        async def collect():
            return [e async for e in llm.LiteLLMClient().stream([{"role": "user", "content": "hi"}])]

        try:
            return asyncio.run(collect())[-1].content, tried
        except llm.LLMError as exc:
            return exc.reason, tried

    return _run


def test_overloaded_models_are_retried(run):
    assert run([503, 503, "hello"]) == ("hello", ["a", "b", "a"])


def test_retries_stop_when_still_overloaded(run):
    assert run([503] * 4) == ("busy", ["a", "b", "a", "b"])


def test_used_up_quota_is_not_retried(run):
    assert run([429, 429]) == ("quota", ["a", "b"])


def test_only_overloaded_models_are_retried(run):
    assert run([429, 503, "hello"]) == ("hello", ["a", "b", "b"])


def test_rejected_key_is_reported(run):
    assert run([401, 401]) == ("auth", ["a", "b"])
