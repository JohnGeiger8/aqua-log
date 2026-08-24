import enum

from sqlalchemy import Boolean, Date, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base
from models.mixins import TimestampMixin, UUIDPKMixin


class TankRole(str, enum.Enum):
    display = "display"
    sump = "sump"
    refugium = "refugium"
    quarantine = "quarantine"
    standalone = "standalone"


class TankType(str, enum.Enum):
    freshwater = "freshwater"
    saltwater = "saltwater"
    brackish = "brackish"


class Tank(Base, UUIDPKMixin, TimestampMixin):
    __tablename__ = "tanks"

    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    parent_tank_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("tanks.id"), nullable=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    volume_gallons: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    tank_role: Mapped[TankRole] = mapped_column(Enum(TankRole), nullable=False)
    type: Mapped[TankType] = mapped_column(Enum(TankType), nullable=False)
    setup_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    user: Mapped["User"] = relationship(back_populates="tanks")
    parent_tank: Mapped["Tank | None"] = relationship(remote_side="Tank.id", backref="child_tanks")
    parameter_readings: Mapped[list["ParameterReading"]] = relationship(back_populates="tank")
    parameter_thresholds: Mapped[list["ParameterThreshold"]] = relationship(back_populates="tank")
    livestock: Mapped[list["Livestock"]] = relationship(back_populates="tank")
    stocking_queue: Mapped[list["StockingQueueItem"]] = relationship(back_populates="tank")
    maintenance_logs: Mapped[list["MaintenanceLog"]] = relationship(back_populates="tank")
    recurring_tasks: Mapped[list["RecurringTask"]] = relationship(back_populates="tank")
