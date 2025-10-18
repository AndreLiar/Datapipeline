"""
Data transformation tools.
"""

import json
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def bulk_data_transform(source_table: str, target_table: str, transformations: str) -> str:
    """
    Applies bulk data transformations. 
    transformations should be a JSON string with transformation rules.
    Example: '{"customer_name": "UPPER(customer_name)", "order_date": "order_date::date"}'
    
    Args:
        source_table: Source table name
        target_table: Target table name
        transformations: JSON string with transformation rules
        
    Returns:
        Transformation results and record count
    """
    try:
        transform_rules = json.loads(transformations)
        
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        with conn.cursor() as cur:
            # Check if source table exists
            cur.execute(f"""
                SELECT COUNT(*) FROM information_schema.tables 
                WHERE table_name = '{source_table}'
            """)
            if cur.fetchone()[0] == 0:
                return f"Error: Source table '{source_table}' does not exist."
            
            # Get source table schema
            cur.execute(f"""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = '{source_table}'
            """)
            source_columns = {row[0]: row[1] for row in cur.fetchall()}
            
            # Build SELECT statement with transformations
            select_parts = []
            for col_name, col_type in source_columns.items():
                if col_name in transform_rules:
                    transformation = transform_rules[col_name]
                    select_parts.append(f"{transformation} as {col_name}")
                else:
                    select_parts.append(col_name)
            
            select_statement = ", ".join(select_parts)
            
            # Create target table with transformed data
            create_table_sql = f"""
                CREATE TABLE {target_table} AS 
                SELECT {select_statement}
                FROM {source_table}
            """
            
            cur.execute(create_table_sql)
            conn.commit()
            
            # Get count of transformed records
            cur.execute(f"SELECT COUNT(*) FROM {target_table}")
            record_count = cur.fetchone()[0]
            
            return f"Successfully created '{target_table}' with {record_count:,} transformed records. Applied transformations: {list(transform_rules.keys())}"
            
    except Exception as e:
        conn.rollback()
        return f"Error performing bulk transformation: {e}"
    finally:
        if conn:
            conn.close()