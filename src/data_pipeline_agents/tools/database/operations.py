"""
Database operation tools for data import/export.
"""

import csv
import pandas as pd
from langchain.tools import tool
from ...config.database import get_db_connection_legacy


@tool
def insert_customers_from_csv(file_path: str) -> str:
    """
    Reads a CSV file with customer data and inserts it into the 'customer' table.
    The CSV file must have the following columns:
    companyname,contactname,contacttitle,address,city,region,postalcode,country,phone,fax
    
    Args:
        file_path: Path to the CSV file containing customer data
        
    Returns:
        Success message with number of customers inserted or error message
    """
    conn = get_db_connection_legacy()
    if conn is None:
        return "Error: Could not connect to the database."

    try:
        with conn.cursor() as cur:
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                next(reader)  # Skip header row
                for row in reader:
                    cur.execute(
                        """
                        INSERT INTO customer (companyname, contactname, contacttitle, address, city, region, postalcode, country, phone, fax)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        row
                    )
            conn.commit()
        # Re-open the file to count the rows, as the reader is exhausted
        with open(file_path, 'r') as f:
            num_customers = len(list(csv.reader(f))) - 1
        return f"Successfully inserted {num_customers} customers."
    except Exception as e:
        conn.rollback()
        return f"Error inserting customers: {e}"
    finally:
        if conn:
            conn.close()


@tool
def get_data_as_dataframe(query: str, file_path: str) -> str:
    """
    Executes a SQL query, saves the result to a CSV file, and returns the file path.
    
    Args:
        query: SQL query to execute
        file_path: Path where to save the CSV file
        
    Returns:
        Success message with file path or error message
    """
    conn = get_db_connection_legacy()
    if conn is None:
        return "Error: Could not connect to the database."

    try:
        df = pd.read_sql_query(query, conn)
        df.to_csv(file_path, index=False)
        return f"Data saved to {file_path}"
    except Exception as e:
        return f"Error executing query: {e}"
    finally:
        if conn:
            conn.close()