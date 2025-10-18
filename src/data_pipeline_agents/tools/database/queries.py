"""
Database query execution tools.
"""

from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def execute_sql(query: str) -> str:
    """
    Executes a SQL query against the Northwind database and returns the result.
    
    Args:
        query: SQL query string to execute
        
    Returns:
        String representation of query results or error message
    """
    conn = get_db_connection_legacy()
    if conn is None:
        return "Error: Could not connect to the database."

    try:
        with conn.cursor() as cur:
            cur.execute(query)
            if cur.description:
                # Fetch all rows and format the result
                rows = cur.fetchall()
                headers = [desc[0] for desc in cur.description]
                result = [dict(zip(headers, row)) for row in rows]
                return str(result)
            else:
                # For queries that don't return rows (e.g., INSERT, UPDATE, DELETE)
                conn.commit()
                return "Query executed successfully."
    except Exception as e:
        return f"Error executing query: {e}"
    finally:
        if conn:
            conn.close()