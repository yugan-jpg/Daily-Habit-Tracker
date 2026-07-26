from datetime import datetime
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class Habit(Base):
    __tablename__ = "habits"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon: Mapped[str] = mapped_column(String(16), default="✨")
    color: Mapped[str] = mapped_column(String(16), default="#7c3aed")
    frequency: Mapped[str] = mapped_column(String(24), default="daily")
    weekdays: Mapped[str | None] = mapped_column(String(32), nullable=True)  # comma-separated Mon=0 ... Sun=6
    weekly_target: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reminder_time: Mapped[str | None] = mapped_column(String(5), nullable=True)
    grace_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    archived: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    checkins: Mapped[list["Checkin"]] = relationship(back_populates="habit", cascade="all, delete-orphan")


class Checkin(Base):
    __tablename__ = "checkins"
    __table_args__ = (UniqueConstraint("habit_id", "date", name="uq_habit_date"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    habit_id: Mapped[int] = mapped_column(ForeignKey("habits.id"), index=True)
    date: Mapped[datetime] = mapped_column(Date, index=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=True)
    habit: Mapped[Habit] = relationship(back_populates="checkins")
