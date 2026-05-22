import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
import os

load_dotenv()

host = os.getenv("host")
database = os.getenv("database")
user = os.getenv("user")
password = os.getenv("password")
port = os.getenv("port")


def connect_db():
    try:
        # Connect to PostgreSQL database
        conn = psycopg2.connect(
            host=host,
            database=database,
            user=user,
            password=password,
            port=port,
        )
        print("Database connection established.")
        return conn
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Error connecting to PostgreSQL database: {error}")


def close_db(conn):
    if conn:
        conn.close()
        print("Database connection closed.")


def execute_query(conn, query, params=None, fetch_one=True):
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute(query, params)
        conn.commit()
        if cursor.description:
            return cursor.fetchone() if fetch_one else cursor.fetchall()

        return None
    except (Exception, psycopg2.DatabaseError) as error:
        conn.rollback()
        print(f"Error: {error}")
        return None


def try_connect_db():

    DATABASE_URL = os.getenv("DATABASE_URL")

    connection = psycopg2.connect(DATABASE_URL)

    if connection:
        print("Database connection successful.")
        return connection
    else:
        print("Failed to connect to the database.")
        return None


def create_notes_table(conn):
    try:
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id SERIAL PRIMARY KEY,
            title TEXT,
            text TEXT,
            code TEXT,
            images JSON,
            tags JSON,
            files JSON,
            is_pinned BOOLEAN DEFAULT FALSE,
            is_archived BOOLEAN DEFAULT FALSE,
            is_trashed BOOLEAN DEFAULT FALSE,
            user_id INTEGER REFERENCES users(id),
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        );
        """)

        conn.commit()
        print("✅ Table created successfully")

    except Exception as e:
        conn.rollback()
        print("❌ Error creating table:", e)

    finally:
        cursor.close()


if __name__ == "__main__":
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
    #     cursor.execute("""
    # ALTER TABLE users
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
    # ADD COLUMN IF NOT EXISTS updated_at TEXT;
    # """)
    #     cursor.execute("""
    # CREATE TABLE IF NOT EXISTS notes (
    #     id SERIAL PRIMARY KEY,
    #     title TEXT,
    #     text TEXT,
    #     code TEXT,

    #     images JSON,
    #     tags JSON,
    #     files JSON,

    #     is_pinned BOOLEAN DEFAULT FALSE,
    #     is_archived BOOLEAN DEFAULT FALSE,
    #     is_trashed BOOLEAN DEFAULT FALSE,

    #     user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,

    #     created_at TIMESTAMP DEFAULT NOW(),
    #     updated_at TIMESTAMP DEFAULT NOW()
    # );
    # """)
    #     conn.commit()
    #     close_db(conn)
    create_notes_table(conn)
