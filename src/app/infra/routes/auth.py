from fastapi import (
    APIRouter,
    Depends
)
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.application.services.auth_service import AuthService
from app.domain.models.user_schema import UserSchema
from app.utils.provider import (
    oauth2_schema,
    get_session,
    get_auth_service
)

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup")
async def signup(
    user_schema: UserSchema,
    session: Session = Depends(get_session),
    auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.signup(user_schema=user_schema, session=session)


@router.post("/signin")
async def signin(
    user_schema: UserSchema,
    session: Session = Depends(get_session),
    auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.signin(user_schema=user_schema, session=session)


@router.post("/signin-form")
async def signin_form(
    request_form: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
    auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.signin_form(request_form=request_form, session=session)


@router.post("/refresh-token")
async def refresh_token(
    token: str = Depends(oauth2_schema),
    session: Session = Depends(get_session),
    auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.refresh_token(token=token, session=session)
