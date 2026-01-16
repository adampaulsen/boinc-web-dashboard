"""Database operations and utilities with optimization"""
import sqlite3
import os
import logging
from contextlib import contextmanager
from .paths import DB_PATH

logger = logging.getLogger(__name__)

@contextmanager
def get_db_connection(timeout=5.0):
    """Get database connection with context manager"""
    conn = sqlite3.connect(DB_PATH, timeout=timeout)
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        conn.close()

def ensure_indexes():
    """Ensure database indexes exist for performance"""
    try:
        with get_db_connection() as conn:
            conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON history(timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_rac ON history(rac)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_gpu_temp ON history(gpu_temp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_cpu_temp ON history(cpu_temp)")
            conn.commit()
            logger.info("Database indexes ensured")
    except Exception as e:
        logger.error(f"Error ensuring indexes: {e}")

def cleanup_old_data(retention_days=365):
    """Clean up old data beyond retention period"""
    try:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM history WHERE timestamp < datetime('now', '-' || ? || ' days')",
                (retention_days,)
            )
            deleted = cursor.rowcount
            conn.commit()
            logger.info(f"Cleaned up {deleted} old records")
            return deleted
    except Exception as e:
        logger.error(f"Error cleaning up old data: {e}")
        return 0
