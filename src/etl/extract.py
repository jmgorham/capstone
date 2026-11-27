import pyodbc
from pathlib import Path
import pandas as pd


def extract_access_table(database_file_path, table_name):
    conn_str = (
        r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
        f"DBQ={database_file_path};"
    )

    conn = pyodbc.connect(conn_str)

    results_df = pd.DataFrame()
    success = False

    try:
        # Connect to microsoft access database
        cursor = conn.cursor()

        # Query all data from table
        cursor.execute(f'SELECT * FROM "{table_name}"')

        # Extract data
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        # Convert data to Pandas DataFrame
        results_df = pd.DataFrame.from_records(rows, columns=columns)

        # Close connection
        cursor.close()

        success = True

    finally:
        conn.close()

    return results_df, success


def extract_single_access_table(database_file_path):
    conn_str = (
        r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
        f"DBQ={database_file_path};"
    )

    conn = pyodbc.connect(conn_str)

    results_df = pd.DataFrame()
    success = False

    try:
        # Connect to microsoft access database
        cursor = conn.cursor()

        # Extract name of table
        tables = [
            table.table_name
            for table in cursor.tables(tableType="TABLE")
        ]
        table_name = tables[0]

        # Query all data from table
        cursor.execute(f'SELECT * FROM "{table_name}"')

        # Extract data
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        # Convert data to Pandas DataFrame
        results_df = pd.DataFrame.from_records(rows, columns=columns)

        # Close connection
        cursor.close()

        success = True

    finally:
        conn.close()

    return results_df, success


def extract_from_csv(csv_file_path):
    df = pd.read_csv(csv_file_path)
    return df
