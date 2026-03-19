from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings

# Pool args only supported by asyncpg, not aiosqlite
connect_args = {}
pool_kwargs = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
else:
    pool_kwargs = {"pool_size": 20, "max_overflow": 10}

engine = create_async_engine(
    settings.database_url,
    echo=settings.app_env == "development",
    connect_args=connect_args,
    **pool_kwargs,
)

SessionFactory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# Sync engine for use in synchronous contexts (e.g., LangGraph tool calls)
_sync_db_url = settings.database_url.replace("postgresql+asyncpg", "postgresql+psycopg2").replace(
    "sqlite+aiosqlite", "sqlite"
)
sync_engine = create_engine(_sync_db_url, echo=settings.app_env == "development")
SyncSessionFactory = sessionmaker(sync_engine, class_=Session, expire_on_commit=False)


async def get_async_session() -> AsyncSession:
    async with SessionFactory() as session:
        yield session
