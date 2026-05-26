"""FAQ knowledge base models."""
import enum
from datetime import datetime
from sqlalchemy import String, Text, Enum, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class FAQCategory(str, enum.Enum):
    leave = "leave"
    payroll = "payroll"
    benefits = "benefits"
    attendance = "attendance"
    reimbursement = "reimbursement"
    workplace = "workplace"


class FAQ(Base):
    __tablename__ = "faqs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    question: Mapped[str] = mapped_column(String(500), index=True)
    answer: Mapped[str] = mapped_column(Text)
    category: Mapped[FAQCategory] = mapped_column(Enum(FAQCategory), index=True)
    tags: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # Stored as JSON list of floats for embedding-based retrieval
    embedding: Mapped[list | None] = mapped_column(JSON, nullable=True)
    language: Mapped[str] = mapped_column(String(10), default="en")
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
