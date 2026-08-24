from datetime import date

from db import SessionLocal
from models import Tank, TankRole, TankType, User
from services.thresholds import seed_default_thresholds

DEFAULT_USER_EMAIL = "default@aqualog.local"


def seed() -> None:
    db = SessionLocal()
    try:
        user = db.query(User).filter_by(email=DEFAULT_USER_EMAIL).first()
        if user is None:
            user = User(email=DEFAULT_USER_EMAIL, display_name="Default User")
            db.add(user)
            db.flush()

        display_tank = db.query(Tank).filter_by(user_id=user.id, tank_role=TankRole.display).first()
        if display_tank is None:
            display_tank = Tank(
                user_id=user.id,
                name="55g Display",
                volume_gallons=55,
                tank_role=TankRole.display,
                type=TankType.freshwater,
                setup_date=date.today(),
            )
            db.add(display_tank)
            db.flush()

            seed_default_thresholds(db, display_tank)

        sump = db.query(Tank).filter_by(user_id=user.id, tank_role=TankRole.sump).first()
        if sump is None:
            sump = Tank(
                user_id=user.id,
                parent_tank_id=display_tank.id,
                name="20g Sump",
                volume_gallons=20,
                tank_role=TankRole.sump,
                type=TankType.freshwater,
                setup_date=date.today(),
            )
            db.add(sump)

        db.commit()
        print(f"Seeded default user {user.email} with tanks: {display_tank.name}, {sump.name}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
