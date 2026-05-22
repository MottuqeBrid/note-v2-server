# routers/user.py
import datetime

from fastapi import APIRouter, Response, status, HTTPException, Request, Cookie, Depends
from models.user_model import User, LoginData, UserUpdate

from config.db_postSQL import connect_db, close_db, execute_query
from config.jwt import create_token, verify_token
from config.password import hash_password, verify_password
from lib.checRole import checkRoleByUserId

router = APIRouter()


# Get all users (admin only)
@router.get("/users")
def get_users(request: Request):
    token = (
        request.headers.get("Authorization").replace("Bearer ", "")
        if request.headers.get("Authorization")
        else None
    )
    print("Token from header:", token)  # Debugging line
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    decoded_payload = verify_token(token)
    user_id = decoded_payload["user_id"]
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    query = "SELECT id, role FROM users WHERE id = %(id)s;"
    conn = connect_db()
    try:
        result = execute_query(conn, query, {"id": user_id})
        if result:
            if result["role"] == "admin":
                users_query = "SELECT * FROM users;"
                users = execute_query(conn, users_query, fetch_one=False)
                return {"users": users}
            else:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have permission to access this resource",
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
            )
    finally:
        close_db(conn)


# Create a new user
@router.post("/user")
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
            token = create_token(result["id"])  # Assuming result["id"] is the user ID
            response.set_cookie(
                key="token",
                value=token,
                httponly=True,
                max_age=3600 * 24 * 35,
                samesite="none",
                secure=False,  # Set to True in production with HTTPS
            )
            return {"message": "User created", "token": token}
        else:
            response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
            return {"message": "Failed to create user", "result": result}
    finally:
        close_db(conn)


# Get current user info
@router.get("/user/me")
def get_current_user(request: Request):
    token = (
        request.headers.get("Authorization").replace("Bearer ", "")
        if request.headers.get("Authorization")
        else None
    )
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    decoded_payload = verify_token(token)
    user_id = decoded_payload["user_id"]
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    query = "SELECT id, username, name, email, age, phone_number, profile_picture, role, bio, images FROM users WHERE id = %(id)s;"
    conn = connect_db()
    try:
        result = execute_query(conn, query, {"id": user_id})
        if result:
            return {"user": result}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
            )
    finally:
        close_db(conn)


# Login
@router.post("/user/login")
def login_user(user_data: LoginData, response: Response):
    query = "SELECT id, password, email FROM users WHERE email = %(email)s;"
    conn = connect_db()
    try:
        result = execute_query(conn, query, {"email": user_data.email})

        if result and verify_password(
            user_data.password, result["password"]
        ):  # Assuming result["password"] is the password
            token = create_token(result["id"])  # Assuming result["id"] is the user ID
            response.set_cookie(
                key="token",
                value=token,
                httponly=True,
                max_age=3600 * 24 * 35,
                samesite="none",
                secure=False,  # Set to True in production with HTTPS
            )
            return {"message": "Login successful", "token": token}
        else:
            response.status_code = status.HTTP_401_UNAUTHORIZED
            return {"message": "Invalid email or password"}
    finally:
        close_db(conn)


# Delete user by ID (admin only)
@router.delete("/user/{id}")
def delete_user(id: int, request: Request):
    token = (
        request.headers.get("Authorization").replace("Bearer ", "")
        if request.headers.get("Authorization")
        else None
    )
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    decoded_payload = verify_token(token)
    user_id = decoded_payload["user_id"]
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )
    conn = connect_db()

    user_role = checkRoleByUserId(conn, user_id)
    if user_role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Access denied"
        )

    query = "DELETE FROM users WHERE id = %(id)s;"

    try:
        execute_query(conn, query, {"id": id})
        return {"message": "User deleted successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete user: {str(e)}",
        )
    finally:
        close_db(conn)


@router.patch("/user/{id}")
def update_user(id: int, user_data: UserUpdate, request: Request):
    print("Received user data for update:", user_data)  # Debugging line
    token = (
        request.headers.get("Authorization").replace("Bearer ", "")
        if request.headers.get("Authorization")
        else None
    )
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    decoded_payload = verify_token(token)
    user_id = decoded_payload["user_id"]
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )
    conn = connect_db()

    user_role = checkRoleByUserId(conn, user_id)
    if user_role != "admin" and user_id != id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Access denied"
        )

    query = """
        UPDATE users
        SET username = %(username)s, name = %(name)s, email = %(email)s, phone_number = %(phone_number)s, role = %(role)s,  updated_at = %(updated_at)s
        WHERE id = %(id)s;
    """

    try:
        execute_query(
            conn,
            query,
            {
                "username": user_data.username,
                "name": user_data.name,
                "email": user_data.email,
                "phone_number": user_data.phone_number,
                "role": user_data.role,
                "updated_at": datetime.datetime.now().isoformat(),
                "id": id,
            },
        )
        return {"message": "User updated successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update user: {str(e)}",
        )
    finally:
        close_db(conn)
