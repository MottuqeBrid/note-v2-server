# routers/user.py
from fastapi import APIRouter
from models.user_model import User

router = APIRouter()


@router.get("/users")
def get_users():
    return {"message": "List of users"}


@router.post("/users")
def create_user(user_data: User):
    return {"message": "User created", "user": user_data}
