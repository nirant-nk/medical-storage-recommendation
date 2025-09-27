from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import text

from .database import get_db
from .auth import create_access_token, verify_password


router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Minimal stub: select by username; since we do not have ORM model here yet, use raw query
    user = db.execute(
        text("SELECT Username, PasswordHash, Role FROM Users WHERE Username=:u AND is_active=1"),
        {"u": form_data.username},
    ).mappings().first()
    if not user or not verify_password(form_data.password, user["PasswordHash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": user["Username"], "role": user["Role"]})
    return {"access_token": token, "token_type": "bearer"}


