from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from models.tank import TankRole, TankType


class TankBase(BaseModel):
    name: str
    volume_gallons: float | None = None
    tank_role: TankRole
    type: TankType
    setup_date: date | None = None
    parent_tank_id: str | None = None
    notes: str | None = None


class TankCreate(TankBase):
    pass


class TankUpdate(BaseModel):
    name: str | None = None
    volume_gallons: float | None = None
    tank_role: TankRole | None = None
    type: TankType | None = None
    setup_date: date | None = None
    parent_tank_id: str | None = None
    notes: str | None = None


class TankChild(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    tank_role: TankRole
    volume_gallons: float | None = None


class TankOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    volume_gallons: float | None = None
    tank_role: TankRole
    type: TankType
    setup_date: date | None = None
    notes: str | None = None
    is_active: bool
    parent_tank_id: str | None = None
    children: list[TankChild] = []
    created_at: datetime
    updated_at: datetime
