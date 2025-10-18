"""
Data pipeline creation and management tools.
"""

import json
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def create_data_pipeline(pipeline_config: str) -> str:
    """
    Creates a data pipeline based on configuration.
    pipeline_config should be JSON with source, transformations, and target info.
    Example: '{"source": "raw_orders", "target": "clean_orders", "steps": ["remove_nulls", "validate_dates"]}'
    
    Args:
        pipeline_config: JSON string with pipeline configuration
        
    Returns:
        Pipeline execution results and statistics
    """
    try:
        config = json.loads(pipeline_config)
        source_table = config.get('source')
        target_table = config.get('target')
        steps = config.get('steps', [])
        
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        results = f"CREATING DATA PIPELINE: {source_table} → {target_table}\n"
        results += "=" * 50 + "\n"
        
        with conn.cursor() as cur:
            # Create staging table
            staging_table = f"{target_table}_staging"
            cur.execute(f"DROP TABLE IF EXISTS {staging_table}")
            cur.execute(f"CREATE TABLE {staging_table} AS SELECT * FROM {source_table}")
            
            # Apply each pipeline step
            for step in steps:
                if step == "remove_nulls":
                    cur.execute(f"SELECT COUNT(*) FROM {staging_table}")
                    before_count = cur.fetchone()[0]
                    
                    # Get columns and remove rows with any nulls
                    cur.execute(f"""
                        SELECT column_name FROM information_schema.columns 
                        WHERE table_name = '{staging_table}'
                    """)
                    columns = [row[0] for row in cur.fetchall()]
                    
                    conditions = [f"{col} IS NOT NULL" for col in columns]
                    where_clause = " AND ".join(conditions)
                    
                    cur.execute(f"DELETE FROM {staging_table} WHERE NOT ({where_clause})")
                    
                    cur.execute(f"SELECT COUNT(*) FROM {staging_table}")
                    after_count = cur.fetchone()[0]
                    removed = before_count - after_count
                    results += f"✓ Removed {removed:,} rows with null values\n"
                    
                elif step == "deduplicate":
                    cur.execute(f"SELECT COUNT(*) FROM {staging_table}")
                    before_count = cur.fetchone()[0]
                    
                    cur.execute(f"""
                        CREATE TABLE {staging_table}_dedup AS 
                        SELECT DISTINCT * FROM {staging_table}
                    """)
                    
                    cur.execute(f"DROP TABLE {staging_table}")
                    cur.execute(f"ALTER TABLE {staging_table}_dedup RENAME TO {staging_table}")
                    
                    cur.execute(f"SELECT COUNT(*) FROM {staging_table}")
                    after_count = cur.fetchone()[0]
                    removed = before_count - after_count
                    results += f"✓ Removed {removed:,} duplicate rows\n"
            
            # Move staging to final table
            cur.execute(f"DROP TABLE IF EXISTS {target_table}")
            cur.execute(f"ALTER TABLE {staging_table} RENAME TO {target_table}")
            
            # Final count
            cur.execute(f"SELECT COUNT(*) FROM {target_table}")
            final_count = cur.fetchone()[0]
            
            conn.commit()
            
            results += f"\n✅ Pipeline completed successfully!\n"
            results += f"Final table '{target_table}' contains {final_count:,} records\n"
            
        return results
        
    except Exception as e:
        if conn:
            conn.rollback()
        return f"Error creating data pipeline: {e}"
    finally:
        if conn:
            conn.close()