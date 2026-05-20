# routers/user.py
from fastapi import APIRouter

router = APIRouter()


@router.get("/users")
def get_users():
    return {"message": "List of users"}


@router.post("/users")
def create_user(user_data: dict):
    return {"message": "User created", "user": user_data}
