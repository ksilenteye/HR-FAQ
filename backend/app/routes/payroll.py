"""Payroll FAQ module routes."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.faq import FAQ, FAQCategory
from app.schemas.faq import FAQResponse
from app.utils.deps import get_current_user

router = APIRouter(prefix="/payroll", tags=["Payroll FAQ"])


@router.get("/faqs", response_model=list[FAQResponse])
def get_payroll_faqs(
    language: str = Query(default="en"),
    search: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(FAQ).filter(
        FAQ.category == FAQCategory.payroll, FAQ.is_active == True, FAQ.language == language
    )
    if search:
        q = q.filter(FAQ.question.ilike(f"%{search}%") | FAQ.answer.ilike(f"%{search}%"))
    return [FAQResponse.model_validate(f) for f in q.all()]
