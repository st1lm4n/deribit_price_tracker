# check_db.py в корне проекта
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine
from sqlalchemy import text
import time


def check_db():
    max_retries = 10
    for i in range(max_retries):
        try:
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                print("Database connection successful!")
                return True
        except Exception as e:
            print(f"Attempt {i+1}/{max_retries}: Database connection failed - {e}")
            time.sleep(2)
    return False


if __name__ == "__main__":
    if check_db():
        sys.exit(0)
    else:
        sys.exit(1)
