from datetime import date
from sqlalchemy import String, Text, Date,ForeignKey
from sqlalchemy.orm import Mapped, mapped_column,relationship
from .database import Base


class Problem(Base):
    __tablename__ = "problems"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    link: Mapped[str | None] = mapped_column(String(500), default=None)
    topic: Mapped[str] = mapped_column(String(50))
    difficulty: Mapped[str] = mapped_column(String(10))
    notes: Mapped[str | None] = mapped_column(Text, default=None)
    solved_on: Mapped[date] = mapped_column(Date, default=date.today)
    next_review: Mapped[date] = mapped_column(Date, default=date.today)
    review_count: Mapped[int] = mapped_column(default=0)
    owner: Mapped["User"] = relationship(back_populates="problems")
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    problems: Mapped[list["Problem"]] = relationship(
        back_populates="owner", cascade="all, delete-orphan"
    )