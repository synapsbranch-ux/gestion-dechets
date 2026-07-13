from typing import Any
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserPublic(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    cell: str
    is_active: bool

    model_config = {"from_attributes": True}


class ApiMessage(BaseModel):
    message: str


class ResourcePayload(BaseModel):
    data: dict[str, Any]
