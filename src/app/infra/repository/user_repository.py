from sqlalchemy.orm import Session

from app.domain.models.database_models import User
from app.domain.repository.user_repository import UserRepository


class UserRepositoryImpl(UserRepository):
    def __init__(self):
        super().__init__()

    def find_by_id(self, id_: int, session: Session) -> User:
        return session.query(User).filter(User.id == id_).first()

    def find_by_email(self, email: str, session: Session) -> User:
        return session.query(User).filter(User.email == email).first()

    def create_user(self, user: User, session: Session) -> None:
        session.add(user)

        session.commit()

