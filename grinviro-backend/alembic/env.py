# alembic/env.py
from logging.config import fileConfig
import os
import sys

from alembic import context
from sqlalchemy import engine_from_config, pool

# ---- Pastikan path ke project root (grinviro-backend) masuk PYTHONPATH ----
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

# ---- Load .env di project root ----
from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, ".env"))

# ---- Alembic config ----
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ---- Import metadata dari app (PASTIKAN semua model ter-import) ----
from app.database import Base
from app import models  # penting: supaya autogenerate “melihat” semua tabel
target_metadata = Base.metadata

# ---- Set DB URL dari env / fallback ke alembic.ini ----
DB_URL = os.getenv("DATABASE_URL") or config.get_main_option("sqlalchemy.url")
if not DB_URL:
    raise RuntimeError("DATABASE_URL tidak ditemukan (.env) dan sqlalchemy.url kosong di alembic.ini")

config.set_main_option("sqlalchemy.url", DB_URL)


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
        config.get_section(config.config_ini_section) or {},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
