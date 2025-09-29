from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from sqlalchemy import (
    create_engine,
    Engine
)
from sqlalchemy.orm import (
    sessionmaker,
    Session
)

from app.application.services.auth_service import AuthService
from app.config.settings import Settings
from app.domain.repository.user_repository import UserRepository
from app.infra.repository.user_repository import UserRepositoryImpl

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/signin-form")


def get_db() -> Engine:
    return create_engine(url="sqlite:///database/base.db")


def get_settings() -> Settings:
    return Settings()


def get_session():
    try:
        Session = sessionmaker(bind=get_db())
        session = Session()
        yield session
    finally:
        session.close()


def get_bcrypt_context() -> CryptContext:
    return CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")


def get_repository() -> UserRepository:
    return UserRepositoryImpl()


def get_oauth2_schema() -> OAuth2PasswordBearer:
    return oauth2_schema


def get_auth_service() -> AuthService:
    return AuthService(
        repository=get_repository(),
        settings=get_settings(),
        bcrypt_context=get_bcrypt_context()
    )
