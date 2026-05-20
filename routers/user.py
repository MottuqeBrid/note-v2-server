# routers/user.py
from fastapi import APIRouter, Response, status
from models.user_model import User

from config.db_postSQL import connect_db, close_db, execute_query
from config.jwt import create_token, verify_token

router = APIRouter()


@router.get("/users")
def get_users():
    return {"message": "List of users"}


@router.post("/users")
def create_user(user_data: User, response: Response):
    query = """
INSERT INTO users (
username, name, email, password, age, phone_number, profile_picture, role, bio, images, created_at, updated_at
) VALUES (
%(username)s, %(name)s, %(email)s, %(password)s, %(age)s, %(phone_number)s, %(profile_picture)s, %(role)s, %(bio)s, %(images)s, %(created_at)s, %(updated_at)s
)
RETURNING id;
"""
    conn = connect_db()
    # print(conn)
    if not conn:
        return {"message": "Failed to connect to database"}

    try:
        find_user_query_email = "SELECT id FROM users WHERE email = %(email)s;"
        existing_user = execute_query(
            conn, find_user_query_email, {"email": user_data.email}
        )
        if existing_user:
            response.status_code = status.HTTP_409_CONFLICT
            return {
                "message": "User with this email already exists",
            }
        find_user_query_username = "SELECT id FROM users WHERE username = %(username)s;"
        existing_user = execute_query(
            conn, find_user_query_username, {"username": user_data.username}
        )
        if existing_user:
            response.status_code = status.HTTP_409_CONFLICT
            return {
                "message": "User with this username already exists",
            }
        result = execute_query(
            conn,
            query,
            {
                "username": user_data.username,
                "name": user_data.name,
                "email": user_data.email,
                "password": user_data.password,
                "age": user_data.age,
                "phone_number": user_data.phone_number,
                "profile_picture": (
                    str(user_data.profile_picture)
                    if user_data.profile_picture
                    else None
                ),
                "role": user_data.role,
                "bio": user_data.bio,
                "images": (
                    [str(img) for img in user_data.images] if user_data.images else None
                ),
                "created_at": user_data.created_at,
                "updated_at": user_data.updated_at,
            },
        )
        if result:
            response.status_code = status.HTTP_201_CREATED
            token = create_token(result[0])  # Assuming result[0] is the user ID
            return {"message": "User created", "token": token}
        else:
            response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            return {"message": "Failed to create user", "result": result}
    finally:
        close_db(conn)
