"""Admin dashboard statistics."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.user import User
from app.models.faq import FAQ
from app.models.chat import ChatSession, ChatMessage
from app.utils.deps import get_admin_user

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db), _: User = Depends(get_admin_user)):
    return {
        "total_users": db.query(func.count(User.id)).scalar(),
        "total_faqs": db.query(func.count(FAQ.id)).filter(FAQ.is_active == True).scalar(),
        "total_sessions": db.query(func.count(ChatSession.id)).scalar(),
        "total_messages": db.query(func.count(ChatMessage.id)).scalar(),
        "faqs_by_category": {
            row[0].value if hasattr(row[0], "value") else row[0]: row[1]
            for row in db.query(FAQ.category, func.count(FAQ.id))
            .filter(FAQ.is_active == True)
            .group_by(FAQ.category)
            .all()
        },
    }


@router.get("/users")
def list_users(db: Session = Depends(get_db), _: User = Depends(get_admin_user)):
    users = db.query(User).order_by(User.created_at.desc()).limit(100).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role.value,
            "department": u.department,
            "is_active": u.is_active,
        }
        for u in users
    ]
