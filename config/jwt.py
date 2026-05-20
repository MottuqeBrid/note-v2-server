import jwt
import datetime

payload = {
    "user_id": 123,
    "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
}
secret_key = "your_super_secret_key"

# Encoding with HS256 algorithm
token = jwt.encode(payload, secret_key, algorithm="HS256")

try:
    decoded_payload = jwt.decode(token, secret_key, algorithms=["HS256"])
    print(decoded_payload)
except jwt.ExpiredSignatureError:
    print("Token has expired")
except jwt.InvalidTokenError:
    print("Invalid token")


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
