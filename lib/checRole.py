from config.db_postSQL import execute_query, connect_db, close_db


def checkRoleByUserId(conn, user_id):
    query = "SELECT role FROM users WHERE id = %s"
    result = execute_query(conn, query, (user_id,), fetch_one=True)
    return result["role"] if result else None
