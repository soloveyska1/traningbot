"""
Database session management
"""
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from src.config import config


class DatabaseManager:
    """Database connection manager"""

    def __init__(self, db_url: str = None):
        self.db_url = db_url or config.database.url
        self.engine = None
        self.session_factory = None

    async def init(self):
        """Initialize database connection"""
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)

        self.engine = create_async_engine(
            self.db_url,
            echo=config.database.echo,
            future=True,
        )

        self.session_factory = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def create_tables(self):
        """Create all tables"""
        from src.database.models import Base
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def close(self):
        """Close database connection"""
        if self.engine:
            await self.engine.dispose()

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get database session"""
        async with self.session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise


# Global database manager instance
db_manager = DatabaseManager()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting database session"""
    async with db_manager.session() as session:
        yield session
