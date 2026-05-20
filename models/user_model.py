from pydantic import BaseModel, EmailStr, Field, field_validator, HttpUrl
from typing import List, Dict, Optional, Annotated
import datetime
from config.password import hash_password


class User(BaseModel):
    id: int
    username: str = Field(min_length=3, max_length=30, description="Unique username")
    name: Annotated[
        str,
        Field(
            title="User's full name",
            description="The full name of the user, including first and last name",
            examples=["John Doe"],
        ),
    ]
    email: Annotated[
        EmailStr,
        Field(
            title="User's email address",
            description="The email address of the user, must be a valid email format",
            examples=["john@example.com"],
        ),
    ]
    password: str
    age: Annotated[
        Optional[int],
        Field(ge=0, description="User's age must be a non-negative integer"),
    ]
    phone_number: Annotated[
        Optional[str],
        Field(
            title="User's phone number",
            description="The phone number of the user, must be a valid format",
            examples=["+1234567890"],
        ),
    ]
    profile_picture: Annotated[
        Optional[HttpUrl],
        Field(
            title="User's profile picture URL",
            description="A URL pointing to the user's profile picture",
            examples=["https://example.com/profile.jpg"],
        ),
    ]
    role: Annotated[
        Optional[str],
        Field(
            title="User's role",
            description="The role of the user in the system, e.g., 'admin', 'user', 'moderator'",
            examples=["admin", "user", "moderator"],
        ),
    ]
    bio: Annotated[
        Optional[str],
        Field(
            title="User's biography",
            description="A brief description of the user's background and interests",
            examples=[
                "Software engineer with a passion for creating innovative solutions."
            ],
        ),
    ]
    image: Annotated[
        Optional[HttpUrl],
        Field(
            title="User's image URL",
            description="A URL pointing to the user's image",
            examples=["https://example.com/image.jpg"],
        ),
    ]

    created_at: str = Field(
        default_factory=lambda: datetime.datetime.now().isoformat(),
        description="Timestamp when the user was created",
    )

    updated_at: str = Field(
        default_factory=lambda: datetime.datetime.now().isoformat(),
        description="Timestamp of last update",
    )

    @field_validator("password", mode="before")
    def _hash_password(cls, v):
        if v is None or v == "":
            return v
        # If the value already looks like a bcrypt/argon2 hash, return as-is
        if isinstance(v, str) and (
            v.startswith("$2a$") or v.startswith("$2b$") or v.startswith("$argon2")
        ):
            return v
        return hash_password(v)
