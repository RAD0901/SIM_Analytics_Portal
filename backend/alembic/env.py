"""
Alembic Configuration File
"""

from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import os
import sys

# Add the backend directory to Python path
# This ensures we can import from app.models
try:
    # When running from alembic directory
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    # Fallback when __file__ is not available
    backend_dir = os.path.dirname(os.path.dirname(os.getcwd()))

if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Import the Base class from models
try:
    from app.models import Base  # type: ignore
except ImportError as e:
    print(f"Error importing models: {e}")
    print(f"Backend directory: {backend_dir}")
    print(f"Python path: {sys.path[:3]}")
    raise

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config  # type: ignore

# Set the database URL from environment or default
# Priority: ENV var > alembic.ini setting > default
database_url = os.getenv("DATABASE_URL")
if database_url:
    config.set_main_option("sqlalchemy.url", database_url)  # type: ignore
elif not config.get_main_option("sqlalchemy.url"):  # type: ignore
    # Fallback to default if not set in alembic.ini
    default_url = "postgresql://sim_user:sim_password@postgres:5432/sim_analytics"
    config.set_main_option("sqlalchemy.url", default_url)  # type: ignore

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:  # type: ignore
    fileConfig(config.config_file_name)  # type: ignore

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")  # type: ignore
    context.configure(  # type: ignore
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():  # type: ignore
        context.run_migrations()  # type: ignore

def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),  # type: ignore
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(  # type: ignore
            connection=connection, 
            target_metadata=target_metadata
        )

        with context.begin_transaction():  # type: ignore
            context.run_migrations()  # type: ignore

if context.is_offline_mode():  # type: ignore
    run_migrations_offline()
else:
    run_migrations_online()
