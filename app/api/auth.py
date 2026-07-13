from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.dependencies import get_current_user
from app.models import AuditLog, User
from app.schemas import ApiMessage, LoginRequest, UserPublic

router = APIRouter(prefix="/api/auth", tags=["Authentification"])
settings = get_settings()


@router.post("/login", response_model=UserPublic)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Courriel ou mot de passe incorrect")
    token = create_access_token(str(user.id), {"role": user.role})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.access_token_expire_minutes * 60,
        path="/",
    )
    db.add(AuditLog(
        user_id=user.id,
        user_name=user.name,
        action="Connexion",
        module="Sécurité",
        details="Connexion au portail FatraPro",
        ip_address=request.client.host if request.client else None,
    ))
    db.commit()
    return user


@router.post("/logout", response_model=ApiMessage)
def logout(request: Request, response: Response, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.add(AuditLog(
        user_id=user.id,
        user_name=user.name,
        action="Déconnexion",
        module="Sécurité",
        details="Déconnexion du portail FatraPro",
        ip_address=request.client.host if request.client else None,
    ))
    db.commit()
    response.delete_cookie("access_token", path="/")
    return {"message": "Session fermée"}


@router.get("/me", response_model=UserPublic)
def me(user: User = Depends(get_current_user)):
    return user
