import psycopg2


def connect_db() -> psycopg2.extensions.connection | None:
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
        return None


def close_db(conn) -> None:
    if conn:
        conn.close()
        print("Database connection closed.")
        return None
    else:
        print("Database connection already closed.")
        return None


def execute_query(conn, query) -> list | None:
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        return cursor.fetchall()
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Error executing query: {error}")
        return None
