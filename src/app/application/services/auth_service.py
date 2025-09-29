from datetime import (
    datetime,
    timedelta,
    timezone
)
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from jose import (
    jwt,
    JWTError
)
from passlib.context import CryptContext
from pydantic import SecretStr
from sqlalchemy.orm import Session
from typing import Literal

from app.config.settings import Settings
from app.domain.models.database_models import User
from app.domain.models.user_schema import UserSchema
from app.domain.repository.user_repository import UserRepository


class AuthService:
    def __init__(self, repository: UserRepository, settings: Settings, bcrypt_context: CryptContext):
        self.__repository = repository
        self.__settings = settings
        self.__bcrypt_context = bcrypt_context

    def signup(self, user_schema: UserSchema, session: Session):
        user = self.__repository.find_by_email(email=user_schema.email, session=session)

        if user:
            raise HTTPException(status_code=400, detail={"error": "User already registered"})

        bcrypt_pass = self.__crypt_password(user_schema.password)

        new_user = User(email=user_schema.email, password=bcrypt_pass)

        self.__repository.create_user(user=new_user, session=session)

        return {"message": f"User '{new_user.email}' created"}

    def signin(self, user_schema: UserSchema, session: Session):
        user = self.__auth_user(
            email=user_schema.email,
            password=user_schema.password,
            session=session
        )

        if not user:
            raise HTTPException(status_code=400, detail={"error": "User not registered or invalid credentials"})

        access_token = self.__create_token(user.email)
        refresh_token = self.__create_token(user.email, 300)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer"
        }

    def signin_form(self, request_form: OAuth2PasswordRequestForm, session: Session):
        u = UserSchema(email=request_form.username, password=request_form.password)

        user = self.__auth_user(
            email=u.email,
            password=u.password,
            session=session
        )

        if not user:
            raise HTTPException(status_code=400, detail={"error": "User not registered or invalid credentials"})

        access_token = self.__create_token(user.email)

        return {
            "access_token": access_token,
            "token_type": "Bearer"
        }

    def __crypt_password(self, password: SecretStr) -> str:
        return self.__bcrypt_context.hash(password.get_secret_value())

    def __create_token(self, id_: str, minutes: int | None = None) -> str:
        exp_date = datetime.now(timezone.utc) + timedelta(minutes=minutes or self.__settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        claims = {
            "sub": str(id_),
            "exp": exp_date
        }

        token = jwt.encode(
            claims=claims,
            key=self.__settings.SECRET_KEY,
            algorithm=self.__settings.SECRET_ALGORITHM
        )

        return token

    def refresh_token(self, token: str, session: Session):
        user = self.__verify_token(token=token, session=session)

        access_token = self.__create_token(user.email)

        return {
            "access_token": access_token,
            "token_type": "Bearer"
        }

    def __verify_token(self, token: str, session: Session) -> User:
        try:
            claims = jwt.decode(token=token, key=self.__settings.SECRET_KEY, algorithms=self.__settings.SECRET_ALGORITHM)
        except JWTError:
            raise HTTPException(status_code=401, detail={"error": "User not authorized. Verify expiration date"})

        user_email = claims.get("sub")

        user = self.__repository.find_by_email(email=user_email, session=session)

        if not user:
            raise HTTPException(status_code=401, detail={"error": "Token for this user does not exist"})

        return user

    def __auth_user(self, email: str, password: SecretStr, session: Session) -> User | Literal[False]:
        user = self.__repository.find_by_email(email=email, session=session)

        if not user or not self.__bcrypt_context.verify(password.get_secret_value(), user.password):
            return False

        return user
