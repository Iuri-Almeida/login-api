from sqlalchemy import (
    Column,
    Integer,
    String
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "user"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    email = Column("email", String)
    password = Column("password", String)

    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password


# migration

# create: alembic revision --autogenerate -m "Initial Migration"
# execute: alembic upgrade head
