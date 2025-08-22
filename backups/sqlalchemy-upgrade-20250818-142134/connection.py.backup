"""
Database Configuration and Connection Management
"""

import os
import logging
from typing import Generator
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
import time

# Configure enhanced enum support
from app.database.enum_config import configure_enum_support, clear_enum_cache, validate_enum_consistency

logger = logging.getLogger(__name__)

class DatabaseConfig:
    """Database configuration settings"""
    
    def __init__(self):
        # Database connection settings
        self.DATABASE_URL = os.getenv(
            "DATABASE_URL", 
            "postgresql://sim_user:sim_password@postgres:5432/sim_analytics"
        )
        
        # Connection pool settings
        self.POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "10"))
        self.MAX_OVERFLOW = int(os.getenv("DB_MAX_OVERFLOW", "20"))
        self.POOL_TIMEOUT = int(os.getenv("DB_POOL_TIMEOUT", "30"))
        self.POOL_RECYCLE = int(os.getenv("DB_POOL_RECYCLE", "3600"))  # 1 hour
        self.POOL_PRE_PING = True  # Verify connections before use
        
        # Query settings
        self.ECHO_SQL = os.getenv("DB_ECHO_SQL", "false").lower() == "true"
        self.STATEMENT_TIMEOUT = int(os.getenv("DB_STATEMENT_TIMEOUT", "300"))  # 5 minutes
        
        # Connection retry settings
        self.MAX_RETRIES = int(os.getenv("DB_MAX_RETRIES", "3"))
        self.RETRY_DELAY = int(os.getenv("DB_RETRY_DELAY", "1"))

# Global database configuration
db_config = DatabaseConfig()

# Create engine with connection pooling
engine = create_engine(
    db_config.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=db_config.POOL_SIZE,
    max_overflow=db_config.MAX_OVERFLOW,
    pool_timeout=db_config.POOL_TIMEOUT,
    pool_recycle=db_config.POOL_RECYCLE,
    pool_pre_ping=db_config.POOL_PRE_PING,
    echo=db_config.ECHO_SQL,
    connect_args={
        "options": f"-c statement_timeout={db_config.STATEMENT_TIMEOUT}s",
        "connect_timeout": 10,
    }
)

# Validate enum consistency on startup (simplified approach)
try:
    from app.database.enum_config import validate_enum_consistency
    if not validate_enum_consistency(engine):
        logger.warning("Enum consistency validation failed")
    else:
        logger.info("Enum consistency validation passed")
except Exception as e:
    logger.warning(f"Could not validate enum consistency: {e}")

# Event listeners for connection management
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Set database-specific settings on connection"""
    if "postgresql" in db_config.DATABASE_URL:
        with dbapi_connection.cursor() as cursor:
            # Set timezone to UTC
            cursor.execute("SET timezone TO 'UTC'")
            # Enable query plan caching
            cursor.execute("SET plan_cache_mode = force_generic_plan")
            # Set work memory for complex queries
            cursor.execute("SET work_mem = '64MB'")

@event.listens_for(engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """Log slow queries"""
    context._query_start_time = time.time()

@event.listens_for(engine, "after_cursor_execute")
def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """Log query execution time"""
    total = time.time() - context._query_start_time
    if total > 1.0:  # Log queries taking more than 1 second
        logger.warning(f"Slow query detected: {total:.2f}s - {statement[:100]}...")

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)

def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get database session
    Use this in FastAPI dependency injection
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager for database session
    Use this for manual session management
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def retry_db_operation(operation, max_retries=None, delay=None):
    """
    Retry database operations with exponential backoff
    
    Args:
        operation: Function to execute
        max_retries: Maximum number of retries (default from config)
        delay: Initial delay between retries (default from config)
    """
    max_retries = max_retries or db_config.MAX_RETRIES
    delay = delay or db_config.RETRY_DELAY
    
    for attempt in range(max_retries + 1):
        try:
            return operation()
        except Exception as e:
            if attempt == max_retries:
                logger.error(f"Database operation failed after {max_retries} retries: {e}")
                raise
            
            wait_time = delay * (2 ** attempt)  # Exponential backoff
            logger.warning(f"Database operation failed (attempt {attempt + 1}), retrying in {wait_time}s: {e}")
            time.sleep(wait_time)

def test_connection() -> bool:
    """Test database connection"""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection successful")
        return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False

def get_connection_info() -> dict:
    """Get current connection pool information"""
    pool = engine.pool
    return {
        "pool_size": getattr(pool, 'size', lambda: 0)(),
        "checked_in": getattr(pool, 'checkedin', lambda: 0)(),
        "checked_out": getattr(pool, 'checkedout', lambda: 0)(),
        "overflow": getattr(pool, 'overflow', lambda: 0)(),
    }

# Health check function
def health_check() -> dict:
    """Comprehensive database health check"""
    try:
        start_time = time.time()
        
        with engine.connect() as conn:
            # Test basic connectivity
            conn.execute(text("SELECT 1"))
            
            # Check if we can query system tables
            result = conn.execute(text("""
                SELECT 
                    count(*) as table_count,
                    current_setting('max_connections') as max_connections,
                    current_setting('shared_buffers') as shared_buffers
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            
            row = result.fetchone()
            response_time = time.time() - start_time
            
            if row:
                return {
                    "status": "healthy",
                    "response_time_ms": round(response_time * 1000, 2),
                    "table_count": row[0],
                    "max_connections": row[1],
                    "shared_buffers": row[2],
                    "pool_info": get_connection_info()
                }
            else:
                return {
                    "status": "unhealthy",
                    "error": "No data returned from health check query",
                    "pool_info": get_connection_info()
                }
            
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "pool_info": get_connection_info()
        }
