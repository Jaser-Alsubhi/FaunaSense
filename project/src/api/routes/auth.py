from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from ...database import get_db
from ...models import User
from ...services.security import (
    hash_password,
    verify_password,
    password_is_strong,
    generate_2fa_secret,
    get_2fa_uri,
    verify_2fa_code,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


class SignupRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    mfa_code: str | None = None


class VerifyMFARequest(BaseModel):
    email: EmailStr
    code: str


@router.post("/signup")
def signup(data: SignupRequest, db: Session = Depends(get_db)):

    # Validate username length
    if len(data.username.strip()) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters.")

    # Validate password strength
    if not password_is_strong(data.password):
        raise HTTPException(
            status_code=400,
            detail="Password must be 10-72 bytes and include uppercase, lowercase, number, and special character.",
        )

    # Check if username or email already exists
    existing_user = db.query(User).filter(
        (User.email == data.email) | (User.username == data.username.strip())
    ).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Username or email already exists.")

    # Generate MFA secret for authenticator app setup
    mfa_secret = generate_2fa_secret()

    # Create user with hashed password only
    user = User(
        username=data.username.strip(),
        email=data.email,
        password_hash=hash_password(data.password),
        mfa_secret=mfa_secret,
        mfa_enabled=False,
    )

    # Save user to database
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Account created. Complete MFA setup.",
        "email": user.email,
        "mfa_uri": get_2fa_uri(user.email, mfa_secret),
    }


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):

    # Fetch user by email
    user = db.query(User).filter(User.email == data.email).first()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    # If MFA is enabled, require the code on the same login form
    if user.mfa_enabled:
        if not data.mfa_code:
            raise HTTPException(status_code=400, detail="MFA code required.")

        if not verify_2fa_code(user.mfa_secret, data.mfa_code):
            raise HTTPException(status_code=401, detail="Invalid MFA code.")

    return {
        "message": "Login successful.",
        "user_id": user.id,
        "username": user.username,
        "email": user.email,
    }


@router.post("/verify-mfa-setup")
def verify_mfa_setup(data: VerifyMFARequest, db: Session = Depends(get_db)):

    # Fetch user by email
    user = db.query(User).filter(User.email == data.email).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    # Ensure MFA secret exists
    if not user.mfa_secret:
        raise HTTPException(status_code=400, detail="MFA not initialised.")

    # Validate authenticator code
    if not verify_2fa_code(user.mfa_secret, data.code):
        raise HTTPException(status_code=401, detail="Invalid authentication code.")

    # Enable MFA after successful setup verification
    user.mfa_enabled = True
    db.commit()

    return {
        "message": "Multi-factor authentication enabled successfully."
    }