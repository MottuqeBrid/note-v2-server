import psycopg2
from psycopg2.extras import RealDictCursor


def connect_db():
    try:
        # Connect to PostgreSQL database
        conn = psycopg2.connect(
            host="localhost",
            database="note",
            user="postgres",
            password="1234",
            port="5432",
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


if __name__ == "__main__":
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
ALTER TABLE users
ADD COLUMN IF NOT EXISTS username TEXT,
ADD COLUMN IF NOT EXISTS name TEXT,
ADD COLUMN IF NOT EXISTS email TEXT,
ADD COLUMN IF NOT EXISTS password TEXT,
ADD COLUMN IF NOT EXISTS age INTEGER,
ADD COLUMN IF NOT EXISTS phone_number TEXT,
ADD COLUMN IF NOT EXISTS profile_picture TEXT,
ADD COLUMN IF NOT EXISTS role TEXT,
ADD COLUMN IF NOT EXISTS bio TEXT,
ADD COLUMN IF NOT EXISTS images TEXT[],
ADD COLUMN IF NOT EXISTS created_at TEXT,
ADD COLUMN IF NOT EXISTS updated_at TEXT;
""")
        conn.commit()
        close_db(conn)
