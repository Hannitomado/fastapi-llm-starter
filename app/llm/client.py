# app/llm/client.py
from typing import List, Dict
from litellm import completion
from app.core.config import settings


def llm_chat(system: str, messages: List[Dict[str, str]]) -> str:
    """
    Provider-aware chat:
    - If LLM_PROVIDER=ollama: call local Ollama (no API key needed).
    - If LLM_PROVIDER=openai: require OPENAI_API_KEY (or return a helpful message).
    - If LLM_BASE_URL is set, we'll route there (works for OpenAI-compatible servers).
    """
    # Build OpenAI-style message list
    payload = [{"role": "system", "content": system}] if system else []
    payload += messages

    provider = (settings.LLM_PROVIDER or "").lower().strip()
    model = settings.LLM_MODEL
    reply = "[LLM disabled: unsupported provider or missing credentials]"

    # Base kwargs for LiteLLM
    kwargs = {
        "model": model,
        "messages": payload,
        "temperature": 0.2,
    }

    try:
        if provider == "ollama":
            # Use Ollama provider; no API key is needed
            kwargs["model"] = f"ollama/{model}"
            if getattr(settings, "LLM_BASE_URL", ""):
                kwargs["api_base"] = settings.LLM_BASE_URL
            resp = completion(**kwargs)
            reply = resp["choices"][0]["message"]["content"]

        elif provider == "openai":
            # Require an API key for OpenAI mode
            if not settings.OPENAI_API_KEY:
                reply = "[LLM disabled: set OPENAI_API_KEY or switch to Ollama]"
            else:
                kwargs["api_key"] = settings.OPENAI_API_KEY
                if getattr(settings, "LLM_BASE_URL", ""):
                    # Optional: custom base for OpenAI-compatible servers
                    kwargs["api_base"] = settings.LLM_BASE_URL
                resp = completion(**kwargs)
                reply = resp["choices"][0]["message"]["content"]

        else:
            # Fallback: allow OpenAI-compatible servers via LLM_BASE_URL + dummy key
            # (advanced use; safe default is to show a helpful message)
            reply = "[LLM disabled: set LLM_PROVIDER to 'ollama' or 'openai']"

    except Exception as e:
        # Keep errors from crashing the app; surface a readable hint
        reply = f"[LLM error: {type(e).__name__}: {e}]"

    return reply
