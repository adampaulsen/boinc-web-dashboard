"""Alembic environment configuration"""
from alembic import context
from sqlalchemy import create_engine
from boinc_monitor.web.utils.paths import DB_PATH

config = context.config
engine = create_engine(f'sqlite:///{DB_PATH}')

if context.is_offline_mode():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url)
else:
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=None)
        with context.begin_transaction():
            context.run_migrations()
