from psycopg_pool import ConnectionPool
from contextlib import contextmanager
import os
from dotenv import load_dotenv

# Global database connection pool
db_pool = None


def init_db():
    # Make database pool globally available
    global db_pool

    # Get database credentials from environment variables
    load_dotenv()

    # Save database credentials as local variables
    db_host = os.getenv('DB_HOST')
    db_port = os.getenv('DB_PORT')
    db_user = os.getenv('DB_USER')
    db_password = os.getenv('DB_PASSWORD')

    # Initialize db_pool connection
    db_pool = ConnectionPool(
        conninfo=(
            f"host={db_host} "
            f"dbname=educational_equity "
            f"user={db_user} "
            f"password={db_password} "
            f"port={db_port}"
        ),
        min_size=1,
        max_size=10,
        open=True
    )


@contextmanager
def get_db_connection():
    with db_pool.connection() as conn:
        yield conn


def close_db():
    global db_pool
    if db_pool:
        db_pool.close()
        db_pool = None
