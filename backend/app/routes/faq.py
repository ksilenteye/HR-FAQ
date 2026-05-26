"""FAQ CRUD routes for admin and public read."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.faq import FAQ, FAQCategory
from app.models.user import User
from app.schemas.faq import FAQCreate, FAQUpdate, FAQResponse
from app.utils.deps import get_current_user, get_admin_user
from app.services.ai_engine import embed_faq_text

router = APIRouter(prefix="/faqs", tags=["FAQ Knowledge Base"])


@router.get("", response_model=list[FAQResponse])
def list_faqs(
    category: FAQCategory | None = None,
    language: str = Query(default="en"),
    search: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(FAQ).filter(FAQ.is_active == True, FAQ.language == language)
    if category:
        q = q.filter(FAQ.category == category)
    if search:
        q = q.filter(FAQ.question.ilike(f"%{search}%") | FAQ.answer.ilike(f"%{search}%"))
    return [FAQResponse.model_validate(f) for f in q.order_by(FAQ.category, FAQ.id).all()]


@router.get("/categories")
def list_categories():
    return [{"value": c.value, "label": c.value.replace("_", " ").title()} for c in FAQCategory]


@router.get("/{faq_id}", response_model=FAQResponse)
def get_faq(faq_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")
    return FAQResponse.model_validate(faq)


@router.post("", response_model=FAQResponse)
async def create_faq(
    data: FAQCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user),
):
    text = f"{data.question}\n{data.answer}"
    embedding = await embed_faq_text(text)
    faq = FAQ(**data.model_dump(), embedding=embedding)
    db.add(faq)
    db.commit()
    db.refresh(faq)
    return FAQResponse.model_validate(faq)


@router.put("/{faq_id}", response_model=FAQResponse)
async def update_faq(
    faq_id: int,
    data: FAQUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user),
):
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(faq, key, value)
    if data.question or data.answer:
        text = f"{faq.question}\n{faq.answer}"
        faq.embedding = await embed_faq_text(text)
    db.commit()
    db.refresh(faq)
    return FAQResponse.model_validate(faq)


@router.delete("/{faq_id}")
def delete_faq(
    faq_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user),
):
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")
    faq.is_active = False
    db.commit()
    return {"message": "FAQ deactivated"}
