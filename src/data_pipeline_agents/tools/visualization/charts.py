"""
Chart creation tools for data visualization.
"""

import pandas as pd
import matplotlib.pyplot as plt
import os
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def create_bar_chart(query: str, title: str, x_label: str, y_label: str, file_path: str) -> str:
    """
    Executes a SQL query and creates a bar chart from the result.
    The query should return two columns, the first for the x-axis and the second for the y-axis.
    The chart is saved to a file.
    
    Args:
        query: SQL query that returns two columns
        title: Chart title
        x_label: X-axis label
        y_label: Y-axis label  
        file_path: Path where to save the chart image
        
    Returns:
        Success message with file path or error message
    """
    conn = get_db_connection_legacy()
    if conn is None:
        return "Error: Could not connect to the database."

    try:
        df = pd.read_sql_query(query, conn)
        if len(df.columns) != 2:
            return "Error: The query must return exactly two columns."

        x = df.columns[0]
        y = df.columns[1]

        plt.figure(figsize=(10, 6))
        plt.bar(df[x], df[y])
        plt.title(title)
        plt.xlabel(x_label)
        plt.ylabel(y_label)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        abs_file_path = os.path.abspath(file_path)
        
        plt.savefig(abs_file_path)
        plt.close()

        if os.path.exists(abs_file_path):
            return f"Bar chart saved to {abs_file_path}"
        else:
            return f"Error: File not found at {abs_file_path} after saving."

    except Exception as e:
        return f"Error creating bar chart: {e}"
    finally:
        if conn:
            conn.close()