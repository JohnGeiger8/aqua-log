import enum

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base
from models.mixins import TimestampMixin, UUIDPKMixin, utcnow


class ParameterType(str, enum.Enum):
    ph = "ph"
    ammonia = "ammonia"
    nitrite = "nitrite"
    nitrate = "nitrate"
    gh = "gh"
    kh = "kh"
    temp = "temp"
    tds = "tds"


class Severity(str, enum.Enum):
    warning = "warning"
    danger = "danger"


class ParameterReading(Base, UUIDPKMixin):
    __tablename__ = "parameter_readings"

    tank_id: Mapped[str] = mapped_column(String(36), ForeignKey("tanks.id"), nullable=False)
    parameter_type: Mapped[ParameterType] = mapped_column(Enum(ParameterType), nullable=False)
    value: Mapped[float] = mapped_column(Numeric, nullable=False)
    unit: Mapped[str] = mapped_column(String, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    tank: Mapped["Tank"] = relationship(back_populates="parameter_readings")


class ParameterThreshold(Base, UUIDPKMixin, TimestampMixin):
    __tablename__ = "parameter_thresholds"

    tank_id: Mapped[str] = mapped_column(String(36), ForeignKey("tanks.id"), nullable=False)
    parameter_type: Mapped[ParameterType] = mapped_column(Enum(ParameterType), nullable=False)
    min_value: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    max_value: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    severity: Mapped[Severity] = mapped_column(Enum(Severity), nullable=False)

    tank: Mapped["Tank"] = relationship(back_populates="parameter_thresholds")
