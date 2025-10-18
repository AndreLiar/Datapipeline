"""
Data quality assessment tools.
"""

from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def data_quality_assessment(table_name: str) -> str:
    """
    Performs comprehensive data quality assessment on a database table.
    Checks for missing values, duplicates, data types, and anomalies.
    
    Args:
        table_name: Name of the database table to assess
        
    Returns:
        Comprehensive data quality report with recommendations
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        results = f"DATA QUALITY ASSESSMENT FOR TABLE: {table_name}\n"
        results += "=" * 50 + "\n\n"
        
        with conn.cursor() as cur:
            # Get table schema
            cur.execute(f"""
                SELECT column_name, data_type, is_nullable 
                FROM information_schema.columns 
                WHERE table_name = '{table_name}'
            """)
            schema = cur.fetchall()
            
            if not schema:
                return f"Error: Table '{table_name}' not found."
            
            results += "SCHEMA INFORMATION:\n"
            for col_name, data_type, is_nullable in schema:
                results += f"  {col_name}: {data_type} ({'NULL' if is_nullable == 'YES' else 'NOT NULL'})\n"
            results += "\n"
            
            # Get total row count
            cur.execute(f"SELECT COUNT(*) FROM {table_name}")
            total_rows = cur.fetchone()[0]
            results += f"TOTAL ROWS: {total_rows:,}\n\n"
            
            # Check for missing values in each column
            results += "MISSING VALUE ANALYSIS:\n"
            missing_data = {}
            for col_name, data_type, is_nullable in schema:
                cur.execute(f"SELECT COUNT(*) FROM {table_name} WHERE {col_name} IS NULL")
                null_count = cur.fetchone()[0]
                null_percentage = (null_count / total_rows) * 100 if total_rows > 0 else 0
                missing_data[col_name] = {'count': null_count, 'percentage': null_percentage}
                results += f"  {col_name}: {null_count:,} ({null_percentage:.2f}%)\n"
            
            # Check for duplicate rows
            cur.execute(f"""
                SELECT COUNT(*) - COUNT(DISTINCT *) as duplicate_count 
                FROM {table_name}
            """)
            duplicate_count = cur.fetchone()[0] or 0
            duplicate_percentage = (duplicate_count / total_rows) * 100 if total_rows > 0 else 0
            results += f"\nDUPLICATE ROWS: {duplicate_count:,} ({duplicate_percentage:.2f}%)\n\n"
            
            # Generate recommendations
            results += "RECOMMENDATIONS:\n"
            high_null_cols = [col for col, data in missing_data.items() if data['percentage'] > 20]
            if high_null_cols:
                results += f"- Investigate high null percentages in: {', '.join(high_null_cols)}\n"
            
            if duplicate_count > 0:
                results += f"- Remove {duplicate_count:,} duplicate rows\n"
            
            if any(missing_data[col]['percentage'] > 50 for col in missing_data):
                results += "- Some columns have >50% missing data - consider dropping or imputing\n"
        
        return results
        
    except Exception as e:
        return f"Error performing data quality assessment: {e}"
    finally:
        if conn:
            conn.close()