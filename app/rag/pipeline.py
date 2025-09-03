from typing import Dict, Any, List
from app.llm.client import llm_chat
from app.rag.retriever import retrieve

SYSTEM_PROMPT = (
    "You are a helpful AI assistant. Answer using ONLY the provided context."
    "If the answer is not contained within the context, say that you don't know the answer in a very polite way. Be concise."
)


def build_context(chunks: List[str]) -> str:
    numbered = [f"[{i+1}] {c}" for i, c in enumerate(chunks)]
    return "\n\n".join(numbered)


def build_user_prompt(question: str, context: str) -> str:
    return f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"


def rag_answer(question: str, top_k: int = 4) -> Dict[str, Any]:
    hits = retrieve(question, top_k=top_k)
    if not hits:
        return {
            "answer": "I'm sorry, I don't have enough information to answer that question.",
            "citations": [],
        }

    chunks = [h[0] for h in hits]
    metas = [h[1] for h in hits]
    ctx = build_context(chunks)
    user_prompt = build_user_prompt(question, ctx)

    reply = llm_chat(
        system=SYSTEM_PROMPT, messages=[{"role": "user", "content": user_prompt}]
    )

    seen = set()
    citations: List[str] = []
    for md in metas:
        src = md.get("source", "unknown")
        if src not in seen:
            seen.add(src)
            citations.append(src)

    return {"answer": reply, "citations": citations}
