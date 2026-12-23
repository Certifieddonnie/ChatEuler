from uuid import uuid4, UUID as UUIDType
from sqlmodel import SQLModel, Field


class User(SQLModel, table=True):
    """ User Model """
    __tablename__ = "users"
    
    user_id: UUIDType = Field(default_factory=uuid4, primary_key=True)
    username: str = Field(unique=True, index=True, nullable=False)
    hashed_password: str = Field(nullable=False)
