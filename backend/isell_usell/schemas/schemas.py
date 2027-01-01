from pydantic import BaseModel, Field, EmailStr
from uuid import UUID
from datetime import date
from typing import Annotated



class UserCreate(BaseModel):
    first_name: Annotated[str, Field(min_length=1, max_length=100)]
    last_name: Annotated[str, Field(min_length=1, max_length=100)]
    email: Annotated[EmailStr, Field(min_length=6, max_length=256)]
    password: Annotated[str, Field(min_length=12, max_length=256)]
    username: Annotated[str, Field(min_length=1, max_length=100)]

class User(BaseModel):
    username: str
    id: UUID
    date_created: date

class UserUpdate(BaseModel):
    username: str | None
    first_name: str | None
    last_name: str | None

class PostCreate(BaseModel):
    title: Annotated[str, Field(max_length=100)]
    content: Annotated[str, Field(max_length=300)] | None = None
    photo: str

class Post(BaseModel):
    id: UUID
    title: str
    content: str
    photo: str
    date_created: date

class PostUpdate(BaseModel):
    title: str | None
    content: str | None
    photo: str | None