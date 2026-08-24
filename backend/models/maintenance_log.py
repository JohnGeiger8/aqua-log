import enum

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base
from models.mixins import UUIDPKMixin, utcnow


class MaintenanceType(str, enum.Enum):
    water_change = "water_change"
    fert_dose = "fert_dose"
    filter_clean = "filter_clean"
    trim = "trim"
    other = "other"


class MaintenanceLog(Base, UUIDPKMixin):
    __tablename__ = "maintenance_logs"

    tank_id: Mapped[str] = mapped_column(String(36), ForeignKey("tanks.id"), nullable=False)
    type: Mapped[MaintenanceType] = mapped_column(Enum(MaintenanceType), nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    volume_gallons: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    performed_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    tank: Mapped["Tank"] = relationship(back_populates="maintenance_logs")
