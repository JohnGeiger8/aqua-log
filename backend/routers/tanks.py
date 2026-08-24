from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db import get_db
from deps import get_current_user
from errors import NotFoundError
from models import Tank, User
from schemas.tank import TankChild, TankCreate, TankOut, TankUpdate
from services.thresholds import seed_default_thresholds

router = APIRouter(prefix="/api/v1/tanks", tags=["tanks"])


def _to_tank_out(tank: Tank) -> TankOut:
    out = TankOut.model_validate(tank)
    out.children = [
        TankChild.model_validate(child) for child in tank.child_tanks if child.is_active
    ]
    return out


def _get_active_tank(db: Session, tank_id: str, user: User) -> Tank:
    tank = (
        db.query(Tank)
        .filter(Tank.id == tank_id, Tank.user_id == user.id, Tank.is_active.is_(True))
        .first()
    )
    if tank is None:
        raise NotFoundError("Tank not found")
    return tank


@router.get("")
def list_tanks(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    tanks = (
        db.query(Tank)
        .filter(Tank.user_id == user.id, Tank.is_active.is_(True), Tank.parent_tank_id.is_(None))
        .all()
    )
    return {"data": [_to_tank_out(t).model_dump(mode="json") for t in tanks], "error": None}


@router.get("/{tank_id}")
def get_tank(
    tank_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> dict:
    tank = _get_active_tank(db, tank_id, user)
    return {"data": _to_tank_out(tank).model_dump(mode="json"), "error": None}


@router.post("", status_code=201)
def create_tank(
    payload: TankCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> dict:
    tank = Tank(user_id=user.id, **payload.model_dump())
    db.add(tank)
    db.flush()
    seed_default_thresholds(db, tank)
    db.commit()
    db.refresh(tank)
    return {"data": _to_tank_out(tank).model_dump(mode="json"), "error": None}


@router.patch("/{tank_id}")
def update_tank(
    tank_id: str,
    payload: TankUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    tank = _get_active_tank(db, tank_id, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(tank, field, value)
    db.commit()
    db.refresh(tank)
    return {"data": _to_tank_out(tank).model_dump(mode="json"), "error": None}


@router.delete("/{tank_id}")
def delete_tank(
    tank_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> dict:
    tank = _get_active_tank(db, tank_id, user)
    tank.is_active = False
    for child in tank.child_tanks:
        child.is_active = False
    db.commit()
    return {"data": {"id": tank.id}, "error": None}
