import asyncio
# asyncio — Python's built-in library for running async (non-blocking) code.
# Needed because our database connection is async, but Alembic itself is not.
# We use asyncio.run() to bridge that gap.

from logging.config import fileConfig
# fileConfig — sets up logging (what gets printed to the terminal) using
# the configuration defined in alembic.ini.

from sqlalchemy import pool
# pool — controls how database connections are managed.
# NullPool means: don't reuse connections, open and close fresh each time.
# Used here because migrations are one-shot operations, not ongoing requests.

from sqlalchemy.engine import Connection
# Connection — a type hint representing an active database connection object.

from sqlalchemy.ext.asyncio import async_engine_from_config
# async_engine_from_config — creates an async database engine (connection factory)
# using settings from a config dictionary (we pass it our DATABASE_URL from .env).

from alembic import context
# context — Alembic's global object that holds migration state, config, and
# the tools to actually run migrations (compare models, generate SQL, etc.).

# Read the alembic.ini config file into the context object
config = context.config

# If a config file path is set (it always is when running `alembic` from CLI),
# set up terminal logging using the settings in that file.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Import the Base class — this is the parent class all our SQLAlchemy models
# inherit from. Base.metadata holds a registry of every table definition.
from app.db.base import Base  # noqa: E402

# Import all model files (users, clients, organizations, etc.).
# This triggers Python to register each model's table into Base.metadata.
# Without this import, Alembic wouldn't know any tables exist.
import app.models  # noqa: E402, F401

# Tell Alembic: "the source of truth for what tables SHOULD exist is Base.metadata"
# Alembic will compare this against the actual database to find differences.
target_metadata = Base.metadata


def get_url() -> str:
    # Read DATABASE_URL from your .env file via the app's settings object.
    # This way the DB connection string is never hardcoded here.
    from app.config import settings
    return settings.database_url


def run_migrations_offline() -> None:
    # "Offline" mode = generate SQL migration scripts WITHOUT connecting to the DB.
    # Useful if you want to review the SQL before running it, or run it manually.
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,           # embed values directly in SQL (no placeholders)
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    # The actual migration logic — given a live DB connection, compare
    # target_metadata (our models) against the DB and apply the differences.
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    # "Online" mode setup — creates a real async connection to the database,
    # then runs migrations through it.

    # Get the alembic.ini config as a plain dict
    configuration = config.get_section(config.config_ini_section, {})

    # Override the DB URL with the one from our .env (ignore alembic.ini's placeholder)
    configuration["sqlalchemy.url"] = get_url()

    # Build the async database engine from the config dict
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,  # no connection pooling — migrations are one-time
    )

    # Open a connection and run migrations synchronously inside the async context
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
        # run_sync wraps the sync function do_run_migrations so it can be
        # called inside an async context without blocking the event loop

    # Clean up — close the engine and release resources
    await connectable.dispose()


def run_migrations_online() -> None:
    # Entry point for "online" mode — uses asyncio.run() to execute the
    # async migration function in a synchronous context (since Alembic's
    # CLI is not async-aware).
    asyncio.run(run_async_migrations())


# --- Entry point ---
# When you run `alembic upgrade head`, Alembic calls this file.
# It checks whether you're in offline or online mode and calls the right function.
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
