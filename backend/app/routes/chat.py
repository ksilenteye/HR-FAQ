"""Chat routes for conversational HR assistant."""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage, MessageRole
from app.models.leave import LeaveBalance
from app.schemas.chat import (
    ChatMessageRequest,
    ChatReplyResponse,
    ChatSessionResponse,
    ChatMessageResponse,
)
from app.utils.deps import get_current_user
from app.services.ai_engine import generate_hr_response

router = APIRouter(prefix="/chat", tags=["Chat"])


def _leave_context(db: Session, user: User, language: str) -> str:
    balances = db.query(LeaveBalance).filter(LeaveBalance.user_id == user.id).all()
    if not balances:
        return ""
    lines = []
    for b in balances:
        lines.append(
            f"- {b.leave_type}: {b.remaining_days} days remaining "
            f"(used {b.used_days}/{b.total_days} in {b.year})"
        )
    header = "Employee Leave Balance:" if language == "en" else "कर्मचारी अवकाश शेष:"
    return header + "\n" + "\n".join(lines)


@router.get("/sessions", response_model=list[ChatSessionResponse])
def list_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
        .all()
    )
    result = []
    for s in sessions:
        resp = ChatSessionResponse.model_validate(s)
        resp.messages = [ChatMessageResponse.model_validate(m) for m in s.messages]
        result.append(resp)
    return result


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    resp = ChatSessionResponse.model_validate(session)
    resp.messages = [ChatMessageResponse.model_validate(m) for m in session.messages]
    return resp


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(session)
    db.commit()
    return {"message": "Session deleted"}


@router.post("/message", response_model=ChatReplyResponse)
async def send_message(
    data: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    language = data.language or current_user.preferred_language

    # Get or create session
    if data.session_id:
        session = (
            db.query(ChatSession)
            .filter(ChatSession.id == data.session_id, ChatSession.user_id == current_user.id)
            .first()
        )
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        title = data.message[:50] + ("..." if len(data.message) > 50 else "")
        session = ChatSession(user_id=current_user.id, title=title, language=language)
        db.add(session)
        db.flush()

    # Save user message
    user_msg = ChatMessage(
        session_id=session.id, role=MessageRole.user, content=data.message
    )
    db.add(user_msg)
    db.flush()

    # Generate AI response
    leave_ctx = _leave_context(db, current_user, language)
    reply_text, sources, _ = await generate_hr_response(
        db, current_user, data.message, language, session.id, leave_ctx
    )

    assistant_msg = ChatMessage(
        session_id=session.id,
        role=MessageRole.assistant,
        content=reply_text,
        sources=json.dumps(sources) if sources else None,
    )
    db.add(assistant_msg)
    session.language = language
    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return ChatReplyResponse(
        session_id=session.id,
        message=ChatMessageResponse.model_validate(user_msg),
        reply=ChatMessageResponse.model_validate(assistant_msg),
        sources=sources,
    )
