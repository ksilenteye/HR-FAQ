"""FAQ retrieval using embeddings (OpenAI) or keyword fallback."""
import math
import re
from typing import Optional
from sqlalchemy.orm import Session
from app.models.faq import FAQ
from app.config import get_settings

settings = get_settings()


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or not a:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    denom = norm_a * norm_b
    return dot / denom if denom else 0.0


def _keyword_score(query: str, faq: FAQ) -> float:
    """Simple keyword overlap when embeddings unavailable."""
    q_words = set(re.findall(r"\w+", query.lower()))
    text = f"{faq.question} {faq.answer} {faq.tags or ''}".lower()
    f_words = set(re.findall(r"\w+", text))
    if not q_words:
        return 0.0
    overlap = len(q_words & f_words)
    return overlap / len(q_words)


async def get_embedding(text: str, client) -> Optional[list[float]]:
    if not client:
        return None
    try:
        resp = await client.embeddings.create(
            model=settings.openai_embedding_model,
            input=text[:8000],
        )
        return resp.data[0].embedding
    except Exception:
        return None


def search_faqs(
    db: Session,
    query: str,
    query_embedding: Optional[list[float]] = None,
    language: str = "en",
    top_k: int = 5,
    category: Optional[str] = None,
) -> list[tuple[FAQ, float]]:
    """Return top-k FAQs ranked by relevance score."""
    q = db.query(FAQ).filter(FAQ.is_active == True, FAQ.language == language)
    if category:
        q = q.filter(FAQ.category == category)
    faqs = q.all()

    if not faqs:
        # Fallback to English if no FAQs in requested language
        faqs = db.query(FAQ).filter(FAQ.is_active == True, FAQ.language == "en").all()

    scored: list[tuple[FAQ, float]] = []
    for faq in faqs:
        if query_embedding and faq.embedding:
            score = _cosine_similarity(query_embedding, faq.embedding)
        else:
            score = _keyword_score(query, faq)
        scored.append((faq, score))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]


def format_context(faqs: list[tuple[FAQ, float]]) -> str:
    """Build context block for LLM prompt."""
    parts = []
    for faq, score in faqs:
        if score < 0.05 and not faqs:
            continue
        parts.append(
            f"[Category: {faq.category.value}]\nQ: {faq.question}\nA: {faq.answer}"
        )
    return "\n\n---\n\n".join(parts) if parts else "No specific HR policy documents matched."


def sources_from_faqs(faqs: list[tuple[FAQ, float]]) -> list[dict]:
    return [
        {"id": f.id, "question": f.question, "category": f.category.value, "score": round(s, 3)}
        for f, s in faqs
        if s > 0.05
    ]
