"""AI response engine with RAG and fallback handling."""
import json
from typing import Optional
from openai import AsyncOpenAI
from sqlalchemy.orm import Session
from app.config import get_settings
from app.models.user import User
from app.models.chat import ChatMessage, MessageRole
from app.services.retrieval import search_faqs, format_context, get_embedding, sources_from_faqs

settings = get_settings()

SYSTEM_PROMPT_EN = """You are an HR FAQ assistant for employees. Answer questions using ONLY the provided HR knowledge base context when possible.
Be professional, concise, and helpful. If the context does not contain the answer, say you don't have that specific policy information and suggest contacting HR at hr@company.com or extension 100.
Never invent specific numbers (salary amounts, leave days) unless they appear in the context or leave balance data provided.
For leave balance questions, use the employee leave data if provided."""

SYSTEM_PROMPT_HI = """आप कर्मचारियों के लिए एक HR FAQ सहायक हैं। जब संभव हो केवल प्रदान किए गए HR ज्ञान आधार संदर्भ का उपयोग करके प्रश्नों का उत्तर दें।
पेशेवर, संक्षिप्त और सहायक रहें। यदि संदर्भ में उत्तर नहीं है, तो कहें कि आपके पास वह विशिष्ट नीति जानकारी नहीं है और HR से संपर्क करने का सुझाव दें।
विशिष्ट संख्याएँ (वेतन, अवकाश दिन) का आविष्कार न करें जब तक वे संदर्भ में न हों।"""

FALLBACK_EN = (
    "I couldn't find specific information about that in our HR knowledge base. "
    "Please contact the HR team at hr@company.com or call extension 100 for personalized assistance."
)
FALLBACK_HI = (
    "मुझे हमारे HR ज्ञान आधार में इसके बारे में विशिष्ट जानकारी नहीं मिली। "
    "कृपया व्यक्तिगत सहायता के लिए hr@company.com पर HR टीम से संपर्क करें।"
)


def _get_openai_client() -> Optional[AsyncOpenAI]:
    if settings.openai_api_key:
        return AsyncOpenAI(api_key=settings.openai_api_key)
    return None


async def generate_hr_response(
    db: Session,
    user: User,
    user_message: str,
    language: str = "en",
    session_id: Optional[int] = None,
    leave_context: str = "",
) -> tuple[str, list[dict], bool]:
    """
    Generate AI response using RAG.
    Returns: (reply_text, sources, used_ai)
    """
    client = _get_openai_client()

    # Retrieve relevant FAQs
    query_embedding = None
    if client:
        query_embedding = await get_embedding(user_message, client)

    relevant = search_faqs(db, user_message, query_embedding, language=language, top_k=5)
    context = format_context(relevant)
    sources = sources_from_faqs(relevant)

    # Build conversation history (last 6 messages)
    history = []
    if session_id:
        msgs = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(6)
            .all()
        )
        for m in reversed(msgs):
            history.append({"role": m.role.value, "content": m.content})

    system = SYSTEM_PROMPT_HI if language == "hi" else SYSTEM_PROMPT_EN
    lang_instruction = "Respond in Hindi." if language == "hi" else "Respond in English."

    user_prompt = f"""HR Knowledge Base Context:
{context}

{leave_context}

Employee Question: {user_message}

{lang_instruction}"""

    if not client:
        # Keyword-only fallback without OpenAI
        if relevant and relevant[0][1] > 0.1:
            best = relevant[0][0]
            prefix = "यहाँ हमारी HR नीति के अनुसार जानकारी है:\n\n" if language == "hi" else "Based on our HR policies:\n\n"
            return prefix + best.answer, sources, False
        return FALLBACK_HI if language == "hi" else FALLBACK_EN, sources, False

    try:
        messages = [{"role": "system", "content": system}]
        messages.extend(history)
        messages.append({"role": "user", "content": user_prompt})

        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            temperature=0.3,
            max_tokens=800,
        )
        reply = response.choices[0].message.content or (FALLBACK_HI if language == "hi" else FALLBACK_EN)
        return reply, sources, True
    except Exception:
        if relevant and relevant[0][1] > 0.1:
            return relevant[0][0].answer, sources, False
        return FALLBACK_HI if language == "hi" else FALLBACK_EN, sources, False


async def embed_faq_text(text: str) -> Optional[list[float]]:
    client = _get_openai_client()
    if not client:
        return None
    return await get_embedding(text, client)
