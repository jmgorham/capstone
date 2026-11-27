"""Functions for the Extract portion of ETL pipelines."""


import pandas as pd
import pyodbc


def extract_access_table(database_file_path, table_name):
    """Extract data from a Microsoft Access database table identified by name.

    This function connects to a Microsoft Access .mdb database file export,
    reads all data from a table identified by name, and returns the results
    formatted as a Pandas DataFrame.

    Args:
        database_file_path (str): path to the mdb file to read
        table_name (str): name of the table to read from

    Returns:
        DataFrame: database table contents
        Boolean: whether the extraction executed successfully without errors
    """
    # Format information for connecting to Microsoft Access database using
    # Pyodbc library
    conn_str = (
        r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
        f"DBQ={database_file_path};"
    )
    conn = pyodbc.connect(conn_str)

    # Initialize return values; this ensures that even if errors arise, the
    # function can return an empty database and mark the extraction as
    # unsuccessful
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

        # Mark extraction as successful
        success = True

    finally:
        conn.close()  # properly close database connection when finished

    return results_df, success


def extract_single_access_table(database_file_path):
    """Extract data from the first table in a Microsoft Access database.

    This function connects to a Microsoft Access .mdb database file export,
    reads all data from a table identified by position, and returns the results
    formatted as a Pandas DataFrame.

    This function is useful for databases with a single table with an
    unkown or inconsitently formatted table name.

    Args:
        database_file_path (str): path to the mdb file to read

    Returns:
        DataFrame: database table contents
        Boolean: whether the extraction executed successfully without errors
    """
    # Format information for connecting to Microsoft Access database using
    # Pyodbc library
    conn_str = (
        r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
        f"DBQ={database_file_path};"
    )
    conn = pyodbc.connect(conn_str)

    # Initialize return values; this ensures that even if errors arise, the
    # function can return an empty database and mark the extraction as
    # unsuccessful
    results_df = pd.DataFrame()
    success = False

    try:
        # Connect to microsoft access database
        cursor = conn.cursor()

        # Extract names of all tables in the database
        tables = [
            table.table_name
            for table in cursor.tables(tableType="TABLE")
        ]

        # Read data from the first table in the list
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

        # Mark extraction as successful
        success = True

    finally:
        conn.close()  # properly close database connection when finished

    return results_df, success


def extract_from_csv(csv_file_path):
    """Extract data from a static CSV file as a Pandas DataFrame.

    Args:
        csv_file_path (str): path to csv file contianing data

    Returns:
        DataFrame: extracted data
    """
    df = pd.read_csv(csv_file_path)
    return df
