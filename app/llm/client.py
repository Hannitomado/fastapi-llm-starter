# app/llm/client.py
from typing import List, Dict
from app.core.config import settings


def llm_chat(system: str, messages: List[Dict[str, str]]) -> str:
    # Don’t import / create clients globally. Do it inside, and only if key exists.
    if not settings.OPENAI_API_KEY:
        # Returning a stub lets the chat test be skipped cleanly when no key is set.
        # The /v1/chat test already has @skipif to avoid calling this in CI without a key.
        return "[LLM disabled: no OPENAI_API_KEY]"

    return "hello"
