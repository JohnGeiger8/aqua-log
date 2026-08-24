import enum

from sqlalchemy import Date, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base
from models.livestock import LivestockCategory
from models.mixins import TimestampMixin, UUIDPKMixin


class StockingQueueStatus(str, enum.Enum):
    pending = "pending"
    added = "added"
    cancelled = "cancelled"


class StockingQueueItem(Base, UUIDPKMixin, TimestampMixin):
    __tablename__ = "stocking_queue"

    tank_id: Mapped[str] = mapped_column(String(36), ForeignKey("tanks.id"), nullable=False)
    common_name: Mapped[str] = mapped_column(String, nullable=False)
    species_name: Mapped[str | None] = mapped_column(String, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[LivestockCategory] = mapped_column(Enum(LivestockCategory), nullable=False)
    planned_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[StockingQueueStatus] = mapped_column(
        Enum(StockingQueueStatus), default=StockingQueueStatus.pending, nullable=False
    )

    tank: Mapped["Tank"] = relationship(back_populates="stocking_queue")
