# app/llm/client.py
from typing import List, Dict
import httpx
import time
from litellm import completion
from app.core.config import settings


def llm_chat(system: str, messages: List[Dict[str, str]]) -> str:
    """
    Provider-aware chat:
    - If LLM_PROVIDER=ollama: call local Ollama REST API (http://localhost:11434).
    - If LLM_PROVIDER=openai: call OpenAI via LiteLLM.
    - Else: return a helpful disabled message.
    """
    # Build OpenAI-style message list (used by both OpenAI + Ollama for consistency)
    payload = [{"role": "system", "content": system}] if system else []
    payload += messages

    provider = (settings.LLM_PROVIDER or "").lower().strip()
    model = settings.LLM_MODEL
    reply = "[LLM disabled: unsupported provider or missing credentials]"

    try:
        if provider == "ollama":
            # Flatten messages into a single prompt string for Ollama
            # Ollama doesn’t use roles, so we just concatenate them.
            prompt_parts = []
            for m in payload:
                role = m["role"].capitalize()
                prompt_parts.append(f"{role}: {m['content']}")
            prompt = "\n".join(prompt_parts)

            # Call Ollama's local REST API
            resp = httpx.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": model,  # e.g. "llama3.1"
                    "prompt": prompt,
                    "stream": False,  # collect the whole reply in one JSON response
                },
                timeout=60.0,
            )
            resp.raise_for_status()
            data = resp.json()
            reply = data.get("response", "").strip()

        elif provider == "openai":
            # Use LiteLLM for OpenAI
            if not settings.OPENAI_API_KEY:
                reply = "[LLM disabled: set OPENAI_API_KEY or switch to Ollama]"
            else:
                resp = completion(
                    model=model,
                    messages=payload,
                    temperature=0.2,
                    api_key=settings.OPENAI_API_KEY,
                    api_base=getattr(settings, "LLM_BASE_URL", None),
                )
                reply = resp["choices"][0]["message"]["content"]

        else:
            reply = "[LLM disabled: set LLM_PROVIDER to 'ollama' or 'openai']"

    except Exception as e:
        reply = f"[LLM error: {type(e).__name__}: {e}]"

    return reply


# --- caching state ---
_last_check_time: float | None = None
_last_check_result: bool = False
_CACHE_TTL = 60.0  # seconds


def llm_ready() -> bool:
    """
    Cached readiness probe.
    Returns cached result if last check was within _CACHE_TTL.
    Otherwise pings the LLM once and updates cache.
    """
    global _last_check_time, _last_check_result

    now = time.time()
    if _last_check_time and (now - _last_check_time) < _CACHE_TTL:
        return _last_check_result

    try:
        reply = llm_chat("", [{"role": "user", "content": "ping"}])
        ok = isinstance(reply, str) and len(reply) > 0
        _last_check_result = ok
    except Exception:
        _last_check_result = False

    _last_check_time = now
    return _last_check_result
