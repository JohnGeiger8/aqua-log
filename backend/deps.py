from fastapi import Depends
from sqlalchemy.orm import Session

from db import get_db
from models import User

DEFAULT_USER_EMAIL = "default@aqualog.local"


def get_current_user(db: Session = Depends(get_db)) -> User:
    user = db.query(User).filter_by(email=DEFAULT_USER_EMAIL).first()
    if user is None:
        raise RuntimeError("Default user not found — run `python seed.py` first")
    return user
