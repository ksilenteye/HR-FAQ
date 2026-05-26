"""Leave balance and policy routes."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.leave import LeaveBalance
from app.models.faq import FAQ, FAQCategory
from app.schemas.leave import LeaveBalanceResponse
from app.schemas.faq import FAQResponse
from app.utils.deps import get_current_user

router = APIRouter(prefix="/leave", tags=["Leave & Benefits"])


@router.get("/balance", response_model=list[LeaveBalanceResponse])
def get_leave_balance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    balances = db.query(LeaveBalance).filter(LeaveBalance.user_id == current_user.id).all()
    return [
        LeaveBalanceResponse(
            leave_type=b.leave_type,
            total_days=b.total_days,
            used_days=b.used_days,
            remaining_days=b.remaining_days,
            year=b.year,
        )
        for b in balances
    ]


@router.get("/policies", response_model=list[FAQResponse])
def get_leave_policies(
    language: str = "en",
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    faqs = (
        db.query(FAQ)
        .filter(FAQ.category == FAQCategory.leave, FAQ.is_active == True, FAQ.language == language)
        .all()
    )
    return [FAQResponse.model_validate(f) for f in faqs]


@router.get("/benefits", response_model=list[FAQResponse])
def get_benefits_faqs(
    language: str = "en",
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    faqs = (
        db.query(FAQ)
        .filter(
            FAQ.category.in_([FAQCategory.benefits, FAQCategory.reimbursement]),
            FAQ.is_active == True,
            FAQ.language == language,
        )
        .all()
    )
    return [FAQResponse.model_validate(f) for f in faqs]
