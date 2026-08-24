import enum

from sqlalchemy import Date, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base
from models.mixins import TimestampMixin, UUIDPKMixin


class LivestockCategory(str, enum.Enum):
    fish = "fish"
    invertebrate = "invertebrate"
    plant = "plant"
    snail = "snail"
    other = "other"


class LivestockStatus(str, enum.Enum):
    active = "active"
    removed = "removed"


class Livestock(Base, UUIDPKMixin, TimestampMixin):
    __tablename__ = "livestock"

    tank_id: Mapped[str] = mapped_column(String(36), ForeignKey("tanks.id"), nullable=False)
    common_name: Mapped[str] = mapped_column(String, nullable=False)
    species_name: Mapped[str | None] = mapped_column(String, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[LivestockCategory] = mapped_column(Enum(LivestockCategory), nullable=False)
    added_date: Mapped[Date] = mapped_column(Date, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[LivestockStatus] = mapped_column(
        Enum(LivestockStatus), default=LivestockStatus.active, nullable=False
    )

    tank: Mapped["Tank"] = relationship(back_populates="livestock")
