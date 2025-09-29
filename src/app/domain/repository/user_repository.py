from typing import Protocol
from sqlalchemy.orm import Session

from app.domain.models.database_models import User


class UserRepository(Protocol):
    def find_by_id(self, id: int, session: Session) -> User: ...
    def find_by_email(self, email: str, session: Session) -> User: ...
    def create_user(self, user: User, session: Session) -> None: ...
