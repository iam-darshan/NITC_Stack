import psycopg
import os
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

database_url = os.getenv("DATABASE_URL")

def get_connection():
    return psycopg.connect(
        database_url,
        connect_timeout=10,
        row_factory=dict_row
    )