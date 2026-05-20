import psycopg2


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


def execute_query(conn, query):
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        conn.commit()
        return cursor.fetchall()
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Error executing query: {error}")
        return None


if __name__ == "__main__":
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
                       id SERIAL PRIMARY KEY,
                       username VARCHAR NOT NULL,
                       email VARCHAR NOT NULL,
                       password VARCHAR NOT NULL
                       );
""")
        cursor.execute("""INSERT INTO users (username, email, password) VALUES
('john_doe', 'john@example', 'password123'),
('jane_smith', 'jane@example', 'password456'),
('bob_jones', 'bob@example', 'password789');""")
        cursor.execute("SELECT * FROM users")
        rows = cursor.fetchall()
        for row in rows:
            print(row)
        # conn.commit()
        cursor.close()
        conn.close()
    else:
        print("Database connection failed.")
