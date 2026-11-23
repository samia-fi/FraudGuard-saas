"""Connexion asynchrone à PostgreSQL : moteur, sessions et classe de base des modèles."""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Classe de base dont héritent TOUS nos modèles (Organization, User...)."""
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Fournit une session de base de données à une route API."""
    async with AsyncSessionLocal() as session:
        yield session
