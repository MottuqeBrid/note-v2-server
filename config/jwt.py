import jwt
import datetime
from dotenv import load_dotenv
import os

load_dotenv()
secret_key = os.getenv("JWT_SECRET_KEY")


def create_token(user_id: int) -> str:
    payload = {
        "user_id": user_id,
        "exp": datetime.datetime.now(datetime.timezone.utc)
        + datetime.timedelta(days=30),  # Token expires in 30 days
    }
    return jwt.encode(payload, secret_key, algorithm="HS256")


def verify_token(token: str) -> dict:
    try:
        decoded_payload = jwt.decode(token, secret_key, algorithms=["HS256"])
        return decoded_payload
    except jwt.ExpiredSignatureError:
        raise Exception("Token has expired")
    except jwt.InvalidTokenError:
        raise Exception("Invalid token")
