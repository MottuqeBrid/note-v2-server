import pymysql
import os
from dotenv import load_dotenv

load_dotenv()


def connect_db():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor,
    )


def execute_query(conn, query, params=None, fetch_one=False):
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            conn.commit()

            if fetch_one:
                return cursor.fetchone()

            return cursor.fetchall()

    except Exception as e:
        conn.rollback()
        print("Database Error:", e)
        return None


if __name__ == "__main__":
    conn = connect_db()
    if conn:
        print("Database connection successful.")
        cursor = conn.cursor()
        # cursor.execute("""ALTER TABLE users
        # ADD COLUMN IF NOT EXISTS id INT PRIMARY KEY,
        # ADD COLUMN IF NOT EXISTS username TEXT,
        # ADD COLUMN IF NOT EXISTS name TEXT,
        # ADD COLUMN IF NOT EXISTS email TEXT,
        # ADD COLUMN IF NOT EXISTS password TEXT,
        # ADD COLUMN IF NOT EXISTS age INTEGER,
        # ADD COLUMN IF NOT EXISTS phone_number TEXT,
        # ADD COLUMN IF NOT EXISTS profile_picture TEXT,
        # ADD COLUMN IF NOT EXISTS role TEXT,
        # ADD COLUMN IF NOT EXISTS bio TEXT,
        # ADD COLUMN IF NOT EXISTS images TEXT[],
        # ADD COLUMN IF NOT EXISTS created_at TEXT,
        # ADD COLUMN IF NOT EXISTS updated_at TEXT;""")
        cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username TEXT,
    name TEXT,
    email TEXT,
    password TEXT,
    age INTEGER,
    phone_number TEXT,
    profile_picture TEXT,
    role TEXT,
    bio TEXT,
    images JSON,
    created_at TEXT,
    updated_at TEXT
);
""")
        conn.close()
    else:
        print("Database connection failed.")
