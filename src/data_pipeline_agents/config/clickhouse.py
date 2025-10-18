"""
ClickHouse data warehouse connection configuration.
"""

import os
from typing import Optional, Any, Dict
from clickhouse_driver import Client
from ..config.settings import get_settings


def get_clickhouse_client() -> Optional[Client]:
    """
    Get ClickHouse client connection.
    
    Returns:
        ClickHouse client instance or None if connection fails
    """
    try:
        settings = get_settings()
        
        client = Client(
            host=settings.clickhouse.host,
            port=settings.clickhouse.port,
            database=settings.clickhouse.database,
            user=settings.clickhouse.user,
            password=settings.clickhouse.password,
            settings={
                'use_numpy': True,
                'send_progress_in_http_headers': True
            }
        )
        
        # Test connection
        client.execute('SELECT 1')
        return client
        
    except Exception as e:
        print(f"Failed to connect to ClickHouse: {e}")
        return None


def get_clickhouse_connection_info() -> Dict[str, Any]:
    """
    Get ClickHouse connection information for debugging.
    
    Returns:
        Dictionary with connection details
    """
    settings = get_settings()
    
    return {
        "host": settings.clickhouse.host,
        "port": settings.clickhouse.port,
        "http_port": settings.clickhouse.http_port,
        "database": settings.clickhouse.database,
        "user": settings.clickhouse.user,
        "url": settings.clickhouse.url,
        "http_url": settings.clickhouse.http_url
    }


def test_clickhouse_connection() -> bool:
    """
    Test ClickHouse connection.
    
    Returns:
        True if connection successful, False otherwise
    """
    client = get_clickhouse_client()
    if client:
        try:
            result = client.execute('SELECT version()')
            print(f"✅ ClickHouse connection successful - Version: {result[0][0]}")
            return True
        except Exception as e:
            print(f"❌ ClickHouse connection test failed: {e}")
            return False
    else:
        print("❌ Failed to establish ClickHouse connection")
        return False


# Legacy compatibility function
def get_clickhouse_connection_legacy():
    """Legacy function for backward compatibility."""
    return get_clickhouse_client()


if __name__ == "__main__":
    # Test the connection
    print("Testing ClickHouse connection...")
    info = get_clickhouse_connection_info()
    print(f"Connection info: {info}")
    test_clickhouse_connection()