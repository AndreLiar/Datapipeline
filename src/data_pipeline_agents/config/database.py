"""
Database connection management with proper connection pooling and error handling.
"""

import psycopg2
from psycopg2 import pool
from contextlib import contextmanager
from typing import Optional, Generator
import logging

from .settings import get_settings

logger = logging.getLogger(__name__)

# Global connection pool
_connection_pool: Optional[psycopg2.pool.SimpleConnectionPool] = None


def initialize_connection_pool(min_connections: int = 1, max_connections: int = 10) -> None:
    """Initialize the database connection pool."""
    global _connection_pool
    
    if _connection_pool is not None:
        logger.warning("Connection pool already initialized")
        return
        
    settings = get_settings()
    
    try:
        _connection_pool = psycopg2.pool.SimpleConnectionPool(
            min_connections,
            max_connections,
            dbname=settings.database.name,
            user=settings.database.user,
            password=settings.database.password,
            host=settings.database.host,
            port=settings.database.port
        )
        logger.info(f"Database connection pool initialized ({min_connections}-{max_connections} connections)")
        
    except psycopg2.OperationalError as e:
        logger.error(f"Failed to initialize connection pool: {e}")
        raise


def get_connection():
    """
    Get a database connection from the pool.
    
    Returns:
        psycopg2.connection: Database connection
        
    Raises:
        psycopg2.OperationalError: If connection fails
    """
    global _connection_pool
    
    if _connection_pool is None:
        initialize_connection_pool()
    
    try:
        connection = _connection_pool.getconn()
        if connection:
            return connection
        else:
            raise psycopg2.OperationalError("No available connections in pool")
            
    except psycopg2.OperationalError as e:
        settings = get_settings()
        logger.error(f"Database connection failed: {e}")
        logger.error(f"Database config: {settings.database.name}@{settings.database.host}:{settings.database.port} (user: {settings.database.user})")
        raise


def return_connection(connection) -> None:
    """Return a connection to the pool."""
    global _connection_pool
    
    if _connection_pool is not None and connection is not None:
        _connection_pool.putconn(connection)


@contextmanager
def get_db_connection() -> Generator[psycopg2.extensions.connection, None, None]:
    """
    Context manager for database connections.
    
    Usage:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM table")
                results = cur.fetchall()
    """
    connection = None
    try:
        connection = get_connection()
        yield connection
    except Exception as e:
        if connection:
            connection.rollback()
        logger.error(f"Database operation failed: {e}")
        raise
    finally:
        if connection:
            return_connection(connection)


def close_connection_pool() -> None:
    """Close all connections in the pool."""
    global _connection_pool
    
    if _connection_pool is not None:
        _connection_pool.closeall()
        _connection_pool = None
        logger.info("Database connection pool closed")


def test_connection() -> bool:
    """
    Test database connectivity.
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                result = cur.fetchone()
                return result[0] == 1
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
        return False


# Legacy compatibility function
def get_db_connection_legacy():
    """
    Legacy function for backward compatibility.
    Returns a single connection (not from pool).
    """
    settings = get_settings()
    
    try:
        conn = psycopg2.connect(
            dbname=settings.database.name,
            user=settings.database.user,
            password=settings.database.password,
            host=settings.database.host,
            port=settings.database.port
        )
        return conn
    except psycopg2.OperationalError as e:
        logger.error(f"Legacy database connection failed: {e}")
        logger.error(f"Database config: {settings.database.name}@{settings.database.host}:{settings.database.port} (user: {settings.database.user})")
        return None


if __name__ == "__main__":
    # Test database connection
    print("Testing database connection...")
    if test_connection():
        print("✅ Database connection successful")
    else:
        print("❌ Database connection failed")