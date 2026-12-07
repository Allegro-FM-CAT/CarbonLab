"""LLM provider adapter with a per-session token counter (owner: Tian).

The provider is chosen by LLM_PROVIDER in .env (see .env.example). Only free tiers or
local models are supported:

- nim     NVIDIA NIM (build.nvidia.com free tier), via langchain-nvidia-ai-endpoints
- gemini  Gemini free tier, via langchain-google-genai (install when first used)
- ollama  local model, via langchain-ollama (install when first used)

`openai_edu` is deliberately not implemented: ChatGPT Edu provides no OpenAI Platform API
key, and "Sign in with ChatGPT" plan-billed inference is documented only for Plus/Pro
users through a TypeScript SDK (checked 2026-12-05; see docs/ai_usage_tian.md).

Keys are read from the environment / .env only; nothing here logs or stores them.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from math import ceil
from pathlib import Path
from typing import Any, Optional, Sequence

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, convert_to_openai_messages

REPO_ROOT = Path(__file__).resolve().parents[2]

# NIM retires models often; the package's built-in catalog still lists retired ones (410 Gone).
# Checked live on 2026-12-05: nemotron-3.5-lightning made a valid tool call (735 tokens, 2.3 s);
# nemotron-3.5-super-vl-120b also works. Override with LLM_MODEL in .env.
DEFAULT_MODELS = {
    "nim": "nvidia/nemotron-3.5-lightning-30b-a3b",
    "gemini": "gemini-2.5-flash",
    "ollama": "llama3.1:8b",
}

# Output cap per call. Nemotron 3.5 reasons before answering: at 1024 a 1-calculation plan was cut off
# (finish_reason=length, empty args); at 4096 a 6-8 calculation plan was cut off; at 8192 it completed
# with ~3,300 output tokens (2026-12-05). Thinking off was cheaper but produced 1x1 vacancy cells.
DEFAULT_MAX_OUTPUT_TOKENS = 8192

# Per-session token cap. PLAN_FINAL.md 6.2 started at 20,000; raised to 40,000 on 2026-12-05 (Tian's
# decision) after the plan's comparison example measured 26,195 tokens. Override: LLM_SESSION_TOKEN_BUDGET.
# Agent-side setting, not a shared contract limit.
DEFAULT_SESSION_TOKEN_BUDGET = 40_000


class TokenBudgetExceeded(RuntimeError):
    """Raised when the session cannot start another model request within its token budget."""


class ProviderNotAvailable(RuntimeError):
    """The configured provider cannot be used (unsupported, missing key or package)."""


def load_env() -> None:
    """Load the repository's .env (if present) without overriding real env vars."""
    load_dotenv(REPO_ROOT / ".env", override=False)


@dataclass
class TokenCounter:
    """Running totals for one session. Reported in traces and the evaluation."""

    input_tokens: int = 0
    output_tokens: int = 0
    calls: int = 0
    per_call: list[dict[str, int]] = field(default_factory=list)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    def add(self, usage: Optional[dict[str, Any]]) -> dict[str, int]:
        usage = usage or {}
        rec = {
            "input_tokens": int(usage.get("input_tokens", 0) or 0),
            "output_tokens": int(usage.get("output_tokens", 0) or 0),
        }
        rec["total_tokens"] = rec["input_tokens"] + rec["output_tokens"]
        self.input_tokens += rec["input_tokens"]
        self.output_tokens += rec["output_tokens"]
        self.calls += 1
        self.per_call.append(rec)
        return rec

    def as_dict(self) -> dict[str, int]:
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "calls": self.calls,
        }


def make_chat_model(provider: Optional[str] = None, model: Optional[str] = None) -> BaseChatModel:
    """Build the chat model for `provider` (default: $LLM_PROVIDER, else 'nim')."""
    load_env()
    provider = (provider or os.environ.get("LLM_PROVIDER") or "nim").strip().lower()
    model = model or os.environ.get("LLM_MODEL") or DEFAULT_MODELS.get(provider)

    if provider == "nim":
        if not os.environ.get("NVIDIA_API_KEY"):
            raise ProviderNotAvailable("LLM_PROVIDER=nim but NVIDIA_API_KEY is not set in .env")
        from langchain_nvidia_ai_endpoints import ChatNVIDIA

        max_out = int(os.environ.get("LLM_MAX_OUTPUT_TOKENS") or DEFAULT_MAX_OUTPUT_TOKENS)
        return ChatNVIDIA(model=model, temperature=0.0, max_completion_tokens=max_out)

    if provider == "gemini":
        if not os.environ.get("GEMINI_API_KEY"):
            raise ProviderNotAvailable("LLM_PROVIDER=gemini but GEMINI_API_KEY is not set in .env")
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
        except ImportError as e:
            raise ProviderNotAvailable("pip install langchain-google-genai to use gemini") from e
        return ChatGoogleGenerativeAI(model=model, temperature=0.0, google_api_key=os.environ["GEMINI_API_KEY"])

    if provider == "ollama":
        try:
            from langchain_ollama import ChatOllama
        except ImportError as e:
            raise ProviderNotAvailable("pip install langchain-ollama to use ollama") from e
        return ChatOllama(model=model, temperature=0.0, base_url=os.environ.get("OLLAMA_BASE_URL"))

    if provider == "openai_edu":
        raise ProviderNotAvailable(
            "openai_edu is not supported: ChatGPT Edu has no Platform API key and Sign in with "
            "ChatGPT inference is Plus/Pro + TypeScript-SDK only. Use nim, gemini or ollama."
        )

    raise ProviderNotAvailable(f"unknown LLM_PROVIDER '{provider}' (use nim, gemini or ollama)")


def _is_transient(e: Exception) -> bool:
    name = type(e).__name__.lower()
    text = str(e).lower()
    return ("timeout" in name or "timed out" in text or isinstance(e, TimeoutError)
            or "429" in text or "too many requests" in text or "503" in text or "service unavailable" in text)


class LLMSession:
    """One chat model plus a token counter and budget for one user session.

    Every LLM call in the agent goes through `invoke`, so the counter is complete.
    """

    def __init__(
        self,
        chat_model: Optional[BaseChatModel] = None,
        *,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        token_budget: Optional[int] = None,
    ) -> None:
        self.chat_model = chat_model if chat_model is not None else make_chat_model(provider, model)
        self.tokens = TokenCounter()
        # Scored run v1: one NIM request exceeded the 60 s read timeout and the workflow failed; transient
        # failures (timeouts, 429/503) are retried with a pause and counted here.
        self.max_transient_retries = 2
        self.retry_backoff_s = 5.0
        self.transient_retries = 0
        if token_budget is None:
            load_env()
            token_budget = int(os.environ.get("LLM_SESSION_TOKEN_BUDGET") or DEFAULT_SESSION_TOKEN_BUDGET)
        self.token_budget = token_budget
        model_kwargs = getattr(self.chat_model, "model_kwargs", None) or {}
        configured_limits = (model_kwargs.get("max_completion_tokens"), getattr(self.chat_model, "max_tokens", None),
                             getattr(self.chat_model, "max_output_tokens", None),
                             getattr(self.chat_model, "num_predict", None))
        self.output_token_reserve = next(
            (limit for limit in configured_limits if isinstance(limit, int) and limit > 0),
            int(os.environ.get("LLM_MAX_OUTPUT_TOKENS") or DEFAULT_MAX_OUTPUT_TOKENS),
        )

    def require_budget(self, messages: Sequence[BaseMessage], tools: Sequence[Any], *, stage: str) -> None:
        """Reserve estimated input and output before sending a model request."""
        payload = {"messages": convert_to_openai_messages(list(messages)), "tools": list(tools)}
        encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        # A conservative estimate for our English/JSON prompts, plus room for provider framing.
        # Exact usage is still counted from the response's metadata.
        estimated_input = ceil(len(encoded) / 3) + 64
        remaining = max(0, self.token_budget - self.tokens.total_tokens)
        if estimated_input + self.output_token_reserve > remaining:
            raise TokenBudgetExceeded(
                f"{remaining:,} tokens remaining. The {stage} call needs an estimated {estimated_input:,} input "
                f"tokens plus a reserve of {self.output_token_reserve:,} output tokens."
            )

    @property
    def model_name(self) -> str:
        return str(getattr(self.chat_model, "model", None) or getattr(self.chat_model, "model_name", "unknown"))

    def invoke(
        self,
        messages: Sequence[BaseMessage],
        tools: Optional[Sequence[Any]] = None,
        tool_choice: Optional[str] = None,
    ) -> AIMessage:
        if self.tokens.total_tokens >= self.token_budget:
            raise TokenBudgetExceeded(
                f"session used {self.tokens.total_tokens} tokens; budget is {self.token_budget}"
            )
        runnable = self.chat_model
        if tools:
            kwargs = {"tool_choice": tool_choice} if tool_choice else {}
            runnable = self.chat_model.bind_tools(list(tools), **kwargs)
        for attempt in range(self.max_transient_retries + 1):
            try:
                msg = runnable.invoke(list(messages))
                break
            except Exception as e:  # noqa: BLE001 - only timeouts / rate limits are retried, others re-raised
                if attempt >= self.max_transient_retries or not _is_transient(e):
                    raise
                self.transient_retries += 1
                time.sleep(self.retry_backoff_s * (attempt + 1))
        if not isinstance(msg, AIMessage):
            raise TypeError(f"expected AIMessage, got {type(msg).__name__}")
        self.tokens.add(msg.usage_metadata)
        return msg
