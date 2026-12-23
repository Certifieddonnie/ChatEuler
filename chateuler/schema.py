from typing import Optional
from uuid import UUID

import strawberry
from graphql import GraphQLError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.future import select
from strawberry.types import Info

from config import db
from model.user import User
from utils import JWTManager, get_bearer_token, get_password_hashed, verify_password, IsAuthenticated

@strawberry.type
class UserType:
    user_id: str
    username: str

@strawberry.type
class Query:
    @strawberry.field(permission_classes=[IsAuthenticated])
    async def current_user(self, info: Info) -> Optional[UserType]:
        token_data = JWTManager.decode_token(get_bearer_token(info))
        async with db.session() as session:
            user = await session.get(User, UUID(token_data["user_id"]))
        
        if user:
            return UserType(user_id=str(user.user_id), username=user.username)
        return None
    
    @strawberry.field
    def home(self) -> str:
        return "Welcome to CHATEULER!"

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_user(self, username: str, password: str) -> UserType:
        db_user = User(username=username, hashed_password=get_password_hashed(password))
        async with db.session() as session:
            session.add(db_user)
            try:
                await session.commit()
            except IntegrityError as e:
                raise GraphQLError("Username is already taken") from e
        
        return UserType(user_id=str(db_user.user_id), username=db_user.username)
    
    @strawberry.mutation
    async def login(self, username: str, password: str) -> str:
        async with db.session() as session:
            result = await session.execute(select(User).where(User.username == username))
            user = result.scalars().first()
        
        if not user or not verify_password(password, user.hashed_password):
            raise GraphQLError("Invalid credentials")
        
        return JWTManager.create_access_token({"user_id": str(user.user_id)})
