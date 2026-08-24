import enum

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base
from models.mixins import TimestampMixin, UUIDPKMixin, utcnow


class FrequencyUnit(str, enum.Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    days = "days"


class RecurringTask(Base, UUIDPKMixin, TimestampMixin):
    __tablename__ = "recurring_tasks"

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    tank_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("tanks.id"), nullable=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    frequency_unit: Mapped[FrequencyUnit] = mapped_column(Enum(FrequencyUnit), nullable=False)
    frequency_value: Mapped[int] = mapped_column(Integer, nullable=False)
    last_completed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    next_due_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    user: Mapped["User"] = relationship(back_populates="recurring_tasks")
    tank: Mapped["Tank | None"] = relationship(back_populates="recurring_tasks")
    completions: Mapped[list["TaskCompletion"]] = relationship(back_populates="task")


class TaskCompletion(Base, UUIDPKMixin):
    __tablename__ = "task_completions"

    task_id: Mapped[str] = mapped_column(String(36), ForeignKey("recurring_tasks.id"), nullable=False)
    completed_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    task: Mapped["RecurringTask"] = relationship(back_populates="completions")
