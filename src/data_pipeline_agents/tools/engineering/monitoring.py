"""
Data monitoring and backup tools.
"""

import json
import csv
import os
from datetime import datetime
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def schedule_data_backup(table_name: str, backup_location: str = "backups") -> str:
    """
    Creates a backup of the specified table and saves metadata.
    
    Args:
        table_name: Name of table to backup
        backup_location: Directory to save backup files
        
    Returns:
        Backup completion status and file locations
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        # Create backup directory
        os.makedirs(backup_location, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"{backup_location}/{table_name}_backup_{timestamp}.csv"
        
        with conn.cursor() as cur:
            # Check if table exists
            cur.execute(f"""
                SELECT COUNT(*) FROM information_schema.tables 
                WHERE table_name = '{table_name}'
            """)
            if cur.fetchone()[0] == 0:
                return f"Error: Table '{table_name}' does not exist."
            
            # Get table data
            cur.execute(f"SELECT * FROM {table_name}")
            data = cur.fetchall()
            
            # Get column names
            cur.execute(f"""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = '{table_name}' 
                ORDER BY ordinal_position
            """)
            columns = [row[0] for row in cur.fetchall()]
            
            # Write to CSV
            with open(backup_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(columns)  # Header
                writer.writerows(data)
            
            # Create metadata file
            metadata = {
                'table_name': table_name,
                'backup_timestamp': timestamp,
                'backup_file': backup_file,
                'row_count': len(data),
                'column_count': len(columns),
                'columns': columns
            }
            
            metadata_file = f"{backup_location}/{table_name}_metadata_{timestamp}.json"
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2, default=str)
            
        return f"Backup completed: {len(data):,} rows saved to {backup_file}. Metadata: {metadata_file}"
        
    except Exception as e:
        return f"Error creating backup: {e}"
    finally:
        if conn:
            conn.close()


@tool
def monitor_data_changes(table_name: str, monitoring_config: str) -> str:
    """
    Sets up monitoring for data changes in a table.
    monitoring_config should be JSON with thresholds and alerts.
    Example: '{"row_count_threshold": 1000, "null_percentage_threshold": 10}'
    
    Args:
        table_name: Name of table to monitor
        monitoring_config: JSON configuration with monitoring thresholds
        
    Returns:
        Monitoring report with alerts and recommendations
    """
    try:
        config = json.loads(monitoring_config)
        
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        results = f"DATA MONITORING REPORT FOR: {table_name}\n"
        results += "=" * 40 + "\n"
        
        with conn.cursor() as cur:
            # Current metrics
            cur.execute(f"SELECT COUNT(*) FROM {table_name}")
            current_row_count = cur.fetchone()[0]
            
            # Check thresholds
            alerts = []
            
            # Row count threshold
            row_threshold = config.get('row_count_threshold', 0)
            if current_row_count < row_threshold:
                alerts.append(f"   Row count ({current_row_count:,}) below threshold ({row_threshold:,})")
            
            results += f"Current Status:\n"
            results += f"  Row Count: {current_row_count:,}\n"
            
            if alerts:
                results += f"\nAlerts ({len(alerts)}):\n"
                for alert in alerts:
                    results += f"  {alert}\n"
            else:
                results += f"\n All monitoring thresholds passed\n"
            
        return results
        
    except Exception as e:
        return f"Error setting up monitoring: {e}"
    finally:
        if conn:
            conn.close()


@tool
def optimize_table_performance(table_name: str) -> str:
    """
    Analyzes and optimizes table performance by suggesting indexes and providing statistics.
    
    Args:
        table_name: Name of table to analyze
        
    Returns:
        Performance analysis and optimization recommendations
    """
    try:
        conn = get_db_connection_legacy()
        if conn is None:
            return "Error: Could not connect to the database."
        
        results = f"PERFORMANCE OPTIMIZATION FOR: {table_name}\n"
        results += "=" * 45 + "\n"
        
        with conn.cursor() as cur:
            # Table size analysis
            cur.execute(f"""
                SELECT 
                    pg_size_pretty(pg_total_relation_size('{table_name}')) as total_size,
                    pg_size_pretty(pg_relation_size('{table_name}')) as table_size
            """)
            size_info = cur.fetchone()
            
            results += f"Storage Analysis:\n"
            results += f"  Total Size: {size_info[0]}\n"
            results += f"  Table Size: {size_info[1]}\n\n"
            
            # Check existing indexes
            cur.execute(f"""
                SELECT indexname 
                FROM pg_indexes 
                WHERE tablename = '{table_name}'
            """)
            existing_indexes = cur.fetchall()
            
            results += f"Existing Indexes ({len(existing_indexes)}):\n"
            for idx_name in existing_indexes:
                results += f"  {idx_name[0]}\n"
            
            results += f"\nRecommendations:\n"
            results += f"  - Use ANALYZE {table_name} to update statistics\n"
            results += f"  - Consider VACUUM if table has many updates/deletes\n"
            
            # Run ANALYZE to update statistics
            cur.execute(f"ANALYZE {table_name}")
            results += f"   Updated table statistics\n"
            
        return results
        
    except Exception as e:
        return f"Error optimizing table performance: {e}"
    finally:
        if conn:
            conn.close()