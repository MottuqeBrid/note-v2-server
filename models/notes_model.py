from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
    HttpUrl,
    computed_field,
)
from typing import List, Dict, Optional, Annotated
import datetime
from config.password import hash_password


class Note(BaseModel):
    title: str
    text: Optional[str] = None
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    code: Optional["Code"] = None
    images: Optional[List["Images"]] = None
    tags: Optional[List[str]] = None
    files: Optional[List["Files"]] = None
    is_pinned: bool = False
    is_archived: bool = False
    is_trashed: bool = False

    @computed_field
    @property
    def updated_at(self) -> str:
        return datetime.datetime.now().isoformat()


class Files(BaseModel):
    file_url: HttpUrl
    file_name: Optional[str] = None
    file_type: Optional[str] = None

    @computed_field
    @property
    def updated_at(self) -> str:
        return datetime.datetime.now().isoformat()

    @computed_field
    @property
    def created_at(self) -> str:
        return datetime.datetime.now().isoformat()


class Images(BaseModel):
    image_url: HttpUrl
    image_name: Optional[str] = None
    image_type: Optional[str] = None

    @computed_field
    @property
    def updated_at(self) -> str:
        return datetime.datetime.now().isoformat()

    @computed_field
    @property
    def created_at(self) -> str:
        return datetime.datetime.now().isoformat()


class Code(BaseModel):
    code_content: str
    code_language: Optional[str] = None

    @computed_field
    @property
    def updated_at(self) -> str:
        return datetime.datetime.now().isoformat()

    @computed_field
    @property
    def created_at(self) -> str:
        return datetime.datetime.now().isoformat()
