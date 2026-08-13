import os

import psycopg
from dotenv import load_dotenv


# Load environment variables from .env
load_dotenv()


DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
}


def get_db_connection():
    """Create and return a PostgreSQL database connection."""

    missing = [
        key
        for key, value in DB_CONFIG.items()
        if value is None
    ]

    if missing:
        raise RuntimeError(
            f"Missing database environment variables: {', '.join(missing)}"
        )

    return psycopg.connect(**DB_CONFIG)