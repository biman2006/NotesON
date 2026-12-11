
from logging.config import fileConfig
from pathlib import Path
import os

from dotenv import load_dotenv
from sqlalchemy import engine_from_config, pool
from alembic import context

# Load project-root environment variables
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

import backend.models.Note as Note
from backend.database import Base
from backend.models import Notes, Category, User

config = context.config

database_url = os.getenv(
    "ALEMBIC_DATABASE_URL",
    "sqlite:///./notes.db"
)

config.set_main_option(
    "sqlalchemy.url",
    database_url.replace("%", "%%")
)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
