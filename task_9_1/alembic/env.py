import os
import sys
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
from dotenv import load_dotenv

# Загружаем .env
load_dotenv()
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app.models import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Безопасная загрузка URL из .env
RAW_URL = os.getenv("DATABASE_URL", "").strip()
if not RAW_URL.startswith("postgresql"):
    raise RuntimeError(
        "DATABASE_URL не найден в .env или имеет неверный формат.\n"
        "   Убедитесь, что .env существует и содержит строку, начинающуюся с 'postgresql'"
    )

config.set_main_option("sqlalchemy.url", RAW_URL)
print(f"Alembic использует URL: {RAW_URL[:50]}...")

target_metadata = Base.metadata

def run_migrations_offline() -> None:
    context.configure(url=RAW_URL, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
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