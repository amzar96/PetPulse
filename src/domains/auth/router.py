import logging

from typing import Any

from authlib.integrations.starlette_client import OAuthError
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from src.config import settings
from src.domains.auth import service
from src.integrations.oauth import oauth
from src.utils.db import get_db

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)


@router.get("/login")
async def login(request: Request, role: str = "OWNER") -> Any:
    role_upper = role.upper()
    if role_upper not in ("OWNER", "SITTER", "ADMIN"):
        role_upper = "OWNER"
    request.session["signup_role"] = role_upper
    redirect_uri = request.url_for("callback")
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/callback", name="callback")
async def callback(request: Request, db: Session = Depends(get_db)) -> RedirectResponse:
    try:
        token = await oauth.google.authorize_access_token(request)
    except OAuthError as e:
        logger.error("oauth error", extra={"error": str(e)})
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OAuth authentication failed",
        )

    userinfo = token.get("userinfo")
    if not userinfo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to retrieve user info from OAuth provider",
        )

    role_str = request.session.pop("signup_role", "OWNER")
    from src.shared.models.enums import UserRole
    try:
        role = UserRole(role_str)
    except ValueError:
        role = UserRole.OWNER

    user = service.get_or_create_user(db, userinfo, role=role)
    profile = service.get_user_profile(user)
    request.session["user"] = profile

    return RedirectResponse(url=f"{settings.FRONTEND_URL}/app")


@router.get("/logout")
async def logout(request: Request) -> dict[str, str]:
    request.session.pop("user", None)
    return {"message": "logged out"}


@router.get("/me")
async def me(request: Request) -> Any:
    user = request.session.get("user")
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    return user


@router.post("/switch-role")
async def switch_role(request: Request, db: Session = Depends(get_db)) -> Any:
    session_user = request.session.get("user")
    if not session_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    body = await request.json()
    role_str = str(body.get("role", "")).upper()

    from src.shared.models.enums import UserRole
    try:
        new_role = UserRole(role_str)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role")

    from src.domains.users.models import User
    current_user = db.query(User).filter(User.id == session_user["id"]).first()
    if not current_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    target_user = service.get_user_by_email_and_role(db, current_user.email, new_role)
    if not target_user:
        target_user = User(
            email=current_user.email,
            full_name=current_user.full_name,
            picture_url=current_user.picture_url,
            role=new_role,
        )
        db.add(target_user)
        db.commit()
        db.refresh(target_user)

    profile = service.get_user_profile(target_user)
    request.session["user"] = profile
    return profile
