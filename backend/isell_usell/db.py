import psycopg
from psycopg import rows
import os
from dotenv import load_dotenv

load_dotenv()

def get_database():
    conn = psycopg.connect(
        host=os.getenv("DB_HOST"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS"),
        row_factory=rows.dict_row, # pyright: ignore
    )
    try:
        yield conn
    except:
        print("Connection Failed")
    finally:
        conn.close