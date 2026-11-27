from psycopg import sql
import pandas as pd
import os


def batch_load_dataframe(conn, df, table_name, batch_size=1000):
    # Get names of columns
    cols = list(df.columns)

    # Format parameterized query for insertion
    query = sql.SQL("""INSERT INTO {} ({}) VALUES ({})""").format(
        sql.Identifier(table_name),
        sql.SQL(', ').join(map(sql.Identifier, cols)),
        sql.SQL(', ').join(sql.Placeholder() for _ in cols)
    )

    # Format all missing values in the dataframe as Python None;
    # this prevents errors with Postgres type conversion
    df = df.astype(object).where(pd.notna(df), None)

    # Format data for insertion as a list of tuples, 1 tuple per row
    rows = list(df.itertuples(index=False, name=None))

    with conn.cursor() as cur:
        # Extract batch of data to load
        for i in range(0, len(rows), batch_size):
            batch = rows[i:i+batch_size]

            # Use executemany to insert all rows in the batch using the
            # query defined above
            cur.executemany(query, batch)


def load_as_intermediate_csv(df, file_name):
    # Check if file already exists
    file_exists = os.path.isfile(file_name)

    # Append data to csv
    df.to_csv(file_name,
              mode='a',  # append mode
              header=not file_exists,  # include header only on first write
              index=False)  # do not include index as a column
