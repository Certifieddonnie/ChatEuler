import os

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from sqlmodel import SQLModel
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = os.getenv('DB_CONFIG')
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM', 'HS256')

if not DB_CONFIG or not SECRET_KEY:
    raise RuntimeError("DB_CONFIG and SECRET_KEY must be set. See .env.example.")

class DatabaseSession:
    def __init__(self,url:str=DB_CONFIG):
        self.engine = create_async_engine(url,echo=True)
        self.SessionLocal = sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    #It generates models into a database
    async def create_all(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
    
    async def drop_all(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.drop_all)
    
    # Close connection
    async def close(self):
        await self.engine.dispose()
    
    # A new session for each request: use as `async with db.session() as session`.
    # Closing it rolls back anything that was not committed.
    def session(self) -> AsyncSession:
        return self.SessionLocal()

db = DatabaseSession()
