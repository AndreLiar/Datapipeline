"""
ClickHouse data warehouse tools for extraction, loading, and raw storage.
"""

import json
import pandas as pd
from typing import Optional, Dict, Any
from langchain.tools import tool
from ...config.clickhouse import get_clickhouse_client
from ...config.database import get_db_connection_legacy


@tool
def extract_to_clickhouse(source_query: str, target_table: str, database: str = "raw_data") -> str:
    """
    Extract data from PostgreSQL and load it into ClickHouse raw storage.
    
    Args:
        source_query: SQL query to extract data from PostgreSQL
        target_table: Target table name in ClickHouse
        database: Target database in ClickHouse (default: raw_data)
        
    Returns:
        Extraction and loading results
    """
    pg_conn = get_db_connection_legacy()
    ch_client = get_clickhouse_client()
    
    if not pg_conn:
        return "Error: Could not connect to PostgreSQL database"
    
    if not ch_client:
        return "Error: Could not connect to ClickHouse warehouse"
    
    try:
        # Extract data from PostgreSQL
        df = pd.read_sql_query(source_query, pg_conn)
        
        if df.empty:
            return f"No data found with query: {source_query}"
        
        # Prepare data for ClickHouse
        # Convert DataFrame to list of tuples for ClickHouse insertion
        data = [tuple(row) for row in df.values]
        columns = list(df.columns)
        
        # Create table in ClickHouse if it doesn't exist
        # Generate CREATE TABLE statement based on pandas dtypes
        column_definitions = []
        for col, dtype in df.dtypes.items():
            if dtype == 'object':
                ch_type = 'String'
            elif dtype in ['int64', 'int32']:
                ch_type = 'Int32'
            elif dtype in ['float64', 'float32']:
                ch_type = 'Float64'
            elif dtype == 'datetime64[ns]':
                ch_type = 'DateTime'
            elif dtype == 'bool':
                ch_type = 'UInt8'
            else:
                ch_type = 'String'
            column_definitions.append(f"{col} {ch_type}")
        
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {database}.{target_table} (
            {', '.join(column_definitions)},
            imported_at DateTime DEFAULT now()
        ) ENGINE = MergeTree()
        ORDER BY imported_at
        """
        
        ch_client.execute(create_table_sql)
        
        # Insert data into ClickHouse
        if data:
            insert_sql = f"INSERT INTO {database}.{target_table} ({', '.join(columns)}) VALUES"
            ch_client.execute(insert_sql, data)
        
        # Get final count
        count_result = ch_client.execute(f"SELECT COUNT(*) FROM {database}.{target_table}")
        total_records = count_result[0][0]
        
        return f"""✅ EXTRACTION TO CLICKHOUSE COMPLETED
Table: {database}.{target_table}
Records extracted: {len(data):,}
Total records in table: {total_records:,}
Columns: {', '.join(columns)}"""
        
    except Exception as e:
        return f"Error during extraction to ClickHouse: {e}"
    finally:
        if pg_conn:
            pg_conn.close()


@tool  
def bulk_load_to_warehouse(csv_file_path: str, target_table: str, database: str = "raw_data") -> str:
    """
    Bulk load CSV data directly into ClickHouse warehouse.
    
    Args:
        csv_file_path: Path to CSV file to load
        target_table: Target table name in ClickHouse
        database: Target database in ClickHouse (default: raw_data)
        
    Returns:
        Bulk loading results
    """
    ch_client = get_clickhouse_client()
    
    if not ch_client:
        return "Error: Could not connect to ClickHouse warehouse"
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_file_path)
        
        if df.empty:
            return f"No data found in CSV file: {csv_file_path}"
        
        # Prepare data for ClickHouse
        data = [tuple(row) for row in df.values]
        columns = list(df.columns)
        
        # Auto-detect column types and create table
        column_definitions = []
        for col, dtype in df.dtypes.items():
            if dtype == 'object':
                ch_type = 'String'
            elif dtype in ['int64', 'int32']:
                ch_type = 'Int32'
            elif dtype in ['float64', 'float32']:
                ch_type = 'Float64'
            elif dtype == 'datetime64[ns]':
                ch_type = 'DateTime'
            elif dtype == 'bool':
                ch_type = 'UInt8'
            else:
                ch_type = 'String'
            column_definitions.append(f"{col} {ch_type}")
        
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {database}.{target_table} (
            {', '.join(column_definitions)},
            imported_at DateTime DEFAULT now()
        ) ENGINE = MergeTree()
        ORDER BY imported_at
        """
        
        ch_client.execute(create_table_sql)
        
        # Bulk insert data
        if data:
            insert_sql = f"INSERT INTO {database}.{target_table} ({', '.join(columns)}) VALUES"
            ch_client.execute(insert_sql, data)
        
        # Get statistics
        count_result = ch_client.execute(f"SELECT COUNT(*) FROM {database}.{target_table}")
        total_records = count_result[0][0]
        
        return f"""✅ BULK LOAD TO WAREHOUSE COMPLETED
Source: {csv_file_path}
Target: {database}.{target_table}
Records loaded: {len(data):,}
Total records in table: {total_records:,}
Columns: {', '.join(columns)}"""
        
    except Exception as e:
        return f"Error during bulk load to warehouse: {e}"


@tool
def create_analytical_tables(source_table: str, target_table: str, aggregation_config: str) -> str:
    """
    Create analytical/fact tables in ClickHouse from raw data.
    
    Args:
        source_table: Source table in raw_data database
        target_table: Target analytical table name  
        aggregation_config: JSON config with aggregations and transformations
        
    Returns:
        Analytical table creation results
    """
    ch_client = get_clickhouse_client()
    
    if not ch_client:
        return "Error: Could not connect to ClickHouse warehouse"
    
    try:
        config = json.loads(aggregation_config)
        
        # Build analytical query
        select_parts = config.get('select', ['*'])
        group_by = config.get('group_by', [])
        where_clause = config.get('where', '')
        order_by = config.get('order_by', [])
        
        select_clause = ', '.join(select_parts)
        
        sql = f"""
        CREATE TABLE analytics.{target_table} 
        ENGINE = MergeTree()
        ORDER BY ({', '.join(order_by) if order_by else 'tuple()'})
        AS SELECT 
            {select_clause}
        FROM raw_data.{source_table}
        """
        
        if where_clause:
            sql += f" WHERE {where_clause}"
        
        if group_by:
            sql += f" GROUP BY {', '.join(group_by)}"
        
        ch_client.execute(sql)
        
        # Get record count
        count_result = ch_client.execute(f"SELECT COUNT(*) FROM analytics.{target_table}")
        record_count = count_result[0][0]
        
        return f"""✅ ANALYTICAL TABLE CREATED
Source: raw_data.{source_table}
Target: analytics.{target_table}
Records: {record_count:,}
Transformations applied: {list(config.keys())}"""
        
    except Exception as e:
        return f"Error creating analytical table: {e}"


@tool
def warehouse_data_quality_check(table_name: str, database: str = "raw_data") -> str:
    """
    Perform data quality checks on ClickHouse warehouse tables.
    
    Args:
        table_name: Table name to check
        database: Database name (default: raw_data)
        
    Returns:
        Data quality assessment results
    """
    ch_client = get_clickhouse_client()
    
    if not ch_client:
        return "Error: Could not connect to ClickHouse warehouse"
    
    try:
        results = f"DATA QUALITY CHECK: {database}.{table_name}\n"
        results += "=" * 50 + "\n"
        
        # Basic statistics
        count_result = ch_client.execute(f"SELECT COUNT(*) FROM {database}.{table_name}")
        total_rows = count_result[0][0]
        results += f"Total rows: {total_rows:,}\n"
        
        # Get column information
        columns_result = ch_client.execute(f"""
            SELECT name, type 
            FROM system.columns 
            WHERE database = '{database}' AND table = '{table_name}'
            AND name != 'imported_at'
        """)
        
        results += f"Columns: {len(columns_result)}\n\n"
        
        # Check for nulls and empty values
        for col_name, col_type in columns_result:
            if 'String' in col_type:
                # For string columns, check empty and null-like values
                empty_check = ch_client.execute(f"""
                    SELECT COUNT(*) FROM {database}.{table_name} 
                    WHERE {col_name} = '' OR {col_name} = 'NULL' OR {col_name} = 'null'
                """)
                empty_count = empty_check[0][0]
                
                if empty_count > 0:
                    results += f"⚠️  {col_name}: {empty_count:,} empty/null values ({empty_count/total_rows*100:.1f}%)\n"
                else:
                    results += f"✅ {col_name}: No empty values\n"
                    
            elif 'Int' in col_type or 'Float' in col_type:
                # For numeric columns, check for zeros and extremes
                stats = ch_client.execute(f"""
                    SELECT 
                        min({col_name}) as min_val,
                        max({col_name}) as max_val,
                        avg({col_name}) as avg_val
                    FROM {database}.{table_name}
                """)
                min_val, max_val, avg_val = stats[0]
                results += f"📊 {col_name}: min={min_val}, max={max_val}, avg={avg_val:.2f}\n"
        
        # Check for duplicates
        duplicate_check = ch_client.execute(f"""
            SELECT COUNT(*) - COUNT(DISTINCT *) as duplicates
            FROM {database}.{table_name}
        """)
        duplicates = duplicate_check[0][0]
        
        if duplicates > 0:
            results += f"\n⚠️  Found {duplicates:,} duplicate rows\n"
        else:
            results += f"\n✅ No duplicate rows found\n"
        
        # Recent data check
        if 'imported_at' in [col[0] for col in columns_result] or True:  # We know imported_at exists
            recent_check = ch_client.execute(f"""
                SELECT 
                    min(imported_at) as oldest,
                    max(imported_at) as newest,
                    COUNT(*) as total
                FROM {database}.{table_name}
            """)
            oldest, newest, total = recent_check[0]
            results += f"\n📅 Data range: {oldest} to {newest}\n"
        
        return results
        
    except Exception as e:
        return f"Error during warehouse data quality check: {e}"


@tool
def optimize_warehouse_table(table_name: str, database: str = "analytics") -> str:
    """
    Optimize ClickHouse warehouse table performance.
    
    Args:
        table_name: Table name to optimize
        database: Database name (default: analytics)
        
    Returns:
        Optimization results
    """
    ch_client = get_clickhouse_client()
    
    if not ch_client:
        return "Error: Could not connect to ClickHouse warehouse"
    
    try:
        results = f"OPTIMIZING WAREHOUSE TABLE: {database}.{table_name}\n"
        results += "=" * 50 + "\n"
        
        # Optimize table (force merge of parts)
        ch_client.execute(f"OPTIMIZE TABLE {database}.{table_name}")
        results += "✅ Table optimization completed\n"
        
        # Get table size information
        size_info = ch_client.execute(f"""
            SELECT 
                formatReadableSize(sum(bytes_on_disk)) as size_on_disk,
                sum(rows) as total_rows,
                count() as parts_count
            FROM system.parts 
            WHERE database = '{database}' AND table = '{table_name}' AND active = 1
        """)
        
        if size_info:
            size_on_disk, total_rows, parts_count = size_info[0]
            results += f"📊 Table size: {size_on_disk}\n"
            results += f"📊 Total rows: {total_rows:,}\n"
            results += f"📊 Parts count: {parts_count}\n"
        
        return results
        
    except Exception as e:
        return f"Error optimizing warehouse table: {e}"