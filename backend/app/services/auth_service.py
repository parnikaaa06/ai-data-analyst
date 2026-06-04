import secrets
from fastapi import HTTPException, Depends, Header
from sqlalchemy.orm import Session
from ..models import User
from ..db import SessionLocal
from typing import Optional

DEFAULT_USERS = [
    {"username": "admin", "password": "pass123", "role": "admin"},
    {"username": "analyst", "password": "pass123", "role": "analyst"},
]


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_default_users():
    db = SessionLocal()
    try:
        for user in DEFAULT_USERS:
            existing = db.query(User).filter(User.username == user["username"]).first()
            if not existing:
                db_user = User(username=user["username"], password=user["password"], role=user["role"])
                db.add(db_user)
        db.commit()
    finally:
        db.close()


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = db.query(User).filter(User.username == username).first()
    if user and user.password == password:
        return user
    return None


def login_user(db: Session, username: str, password: str) -> str:
    user = authenticate_user(db, username, password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = secrets.token_urlsafe(24)
    user.token = token
    db.add(user)
    db.commit()
    return token


def get_current_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)) -> User:
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Invalid authorization schema")
    user = db.query(User).filter(User.token == token).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user


def require_role(role: str):
    def role_checker(user: User = Depends(get_current_user)):
        if user.role != role and user.role != "admin":
            raise HTTPException(status_code=403, detail="Insufficient privileges")
        return user
    return role_checker
