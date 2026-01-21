# init_db.py в корне проекта
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import wait_for_db, create_tables, engine
from sqlalchemy import text
import time


def main():
    print("Waiting for database to be ready...")
    if not wait_for_db(max_retries=30, delay=2):
        print("ERROR: Could not connect to database")
        sys.exit(1)

    print("Creating tables...")
    if create_tables():
        print("Database initialized successfully!")

        # Проверяем таблицу
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM prices"))
            count = result.scalar()
            print(f"Table 'prices' exists with {count} records")
    else:
        print("ERROR: Failed to create tables")
        sys.exit(1)


if __name__ == "__main__":
    main()
