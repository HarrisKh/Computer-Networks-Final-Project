"""
auth.py  –  YOUR WORK (Step 4)
All authentication routes, using partner's existing database/models structure.

Routes:
    POST /api/v1/auth/register
    POST /api/v1/auth/login
    POST /api/v1/auth/logout
    PUT  /api/v1/auth/change-password
    GET  /api/v1/auth/me
"""

import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, field_validator
from sqlalchemy.orm import Session

from .database import get_db
from .models import User

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

# ── Config (from .env) ────────────────────────────────────────────────────────

JWT_SECRET          = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM       = "HS256"
JWT_EXPIRE_MINUTES  = 30
COOKIE_SECURE       = os.getenv("COOKIE_SECURE", "false").lower() == "true"


# ── Pydantic schemas (request / response bodies) ──────────────────────────────

class RegisterRequest(BaseModel):
    email:    EmailStr
    username: str
    password: str

    @field_validator("password")
    @classmethod
    def password_length(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v


class LoginRequest(BaseModel):
    email:    EmailStr
    password: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def new_password_length(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("New password must be at least 6 characters")
        return v


# ── Helpers ───────────────────────────────────────────────────────────────────

def _hash_password(plain: str) -> str:
    """Hash a plain-text password with bcrypt. Never store plain passwords."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def _verify_password(plain: str, hashed: str) -> bool:
    """Return True if plain password matches the stored bcrypt hash."""
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def _create_token(user_id: int, role: str) -> str:
    """
    Sign a JWT with HS256.
    Payload:
        sub  = user id (string, per JWT spec)
        role = 'user' or 'admin'
        exp  = expiry timestamp (UTC)
        iat  = issued-at timestamp (UTC)

    NOTE: JWT is SIGNED (tamper-proof) but NOT encrypted.
    The payload is just base64 – don't put secrets inside it.
    """
    payload = {
        "sub":  str(user_id),
        "role": role,
        "exp":  datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES),
        "iat":  datetime.now(timezone.utc),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def _decode_token(token: str) -> dict:
    """Decode and verify a JWT. Raises jwt.PyJWTError on failure."""
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])


def _set_cookie(response: Response, token: str) -> None:
    """
    Attach the JWT as an httponly cookie.
    httponly=True  → JavaScript cannot read it (XSS protection)
    samesite=strict → only sent on same-origin requests (CSRF protection)
    secure=True    → only sent over HTTPS (enabled in Phase 3)
    """
    response.set_cookie(
        key="token",
        value=token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        max_age=JWT_EXPIRE_MINUTES * 60,
    )


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """
    Dependency: reads the JWT cookie, verifies it, returns the User.
    Use this in any route that requires login.
    Raises 401 if not logged in or token is invalid/expired.
    """
    token = request.cookies.get("token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated – please log in")

    try:
        payload = _decode_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Session expired – please log in again")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user


# ── POST /api/v1/auth/register ────────────────────────────────────────────────

@router.post("/register", status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    """
    Create a new account.
    Password is hashed with bcrypt before saving – never stored as plain text.
    """
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=body.email,
        username=body.username,
        password_hash=_hash_password(body.password),
        role="user",   # default role; promote to admin manually in DB
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "success": True,
        "message": "Account created",
        "data": {"id": user.id, "email": user.email, "role": user.role},
    }


# ── POST /api/v1/auth/login ───────────────────────────────────────────────────

@router.post("/login")
def login(body: LoginRequest, response: Response, db: Session = Depends(get_db)):
    """
    Verify credentials. On success, sign a JWT and return it in a Set-Cookie header.
    The token is NEVER returned in the JSON body – only in the cookie.
    401 if email not found OR password is wrong (same message – don't leak which).
    """
    user = db.query(User).filter(User.email == body.email).first()

    if not user or not _verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = _create_token(user.id, user.role)
    _set_cookie(response, token)

    return {
        "success": True,
        "message": "Logged in",
        "data": {"id": user.id, "role": user.role},
    }


# ── POST /api/v1/auth/logout ──────────────────────────────────────────────────

@router.post("/logout")
def logout(response: Response):
    """
    Clear the auth cookie.
    No DB query needed – JWT is stateless, we just delete the cookie.
    """
    response.delete_cookie(key="token", httponly=True, samesite="strict")
    return {"success": True, "message": "Logged out"}


# ── PUT /api/v1/auth/change-password ─────────────────────────────────────────

@router.put("/change-password")
def change_password(
    body: ChangePasswordRequest,
    db:   Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Change the logged-in user's password.
    Old password must be correct first (stops someone who stole the cookie
    from permanently locking out the real owner).
    """
    if not _verify_password(body.old_password, current_user.password_hash):
        raise HTTPException(status_code=401, detail="Old password is incorrect")

    current_user.password_hash = _hash_password(body.new_password)
    db.commit()

    return {"success": True, "message": "Password changed"}


# ── GET /api/v1/auth/me ───────────────────────────────────────────────────────

@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    """
    Returns who is currently logged in.
    The frontend calls this on page load to know the user's name and role.
    401 if not logged in.
    """
    return {
        "success": True,
        "data": {
            "id":       current_user.id,
            "email":    current_user.email,
            "username": current_user.username,
            "role":     current_user.role,
        },
    }

