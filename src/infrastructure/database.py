from contextlib import asynccontextmanager
from pathlib import Path

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base

from src.core.config import settings

Base = declarative_base()


class Database:
    def __init__(self) -> None:
        db_path = Path(settings.SQLITE_DATABASE_PATH)
        db_path.parent.mkdir(parents=True, exist_ok=True)

        self._db_url = settings.sqlite_url
        self._engine = create_async_engine(
            self._db_url,
            echo=False,
            connect_args={"check_same_thread": False},
        )
        self._async_session_maker = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def init_db(self) -> None:
        """Проверка подключения к БД при старте приложения."""
        async with self._engine.connect() as conn:
            await conn.run_sync(lambda _: None)

    async def dispose(self) -> None:
        await self._engine.dispose()

    @asynccontextmanager
    async def session(self) -> AsyncSession:
        async with self._async_session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise


database = Database()


async def get_db() -> AsyncSession:
    async with database.session() as session:
        yield session
