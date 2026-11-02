from pydantic import BaseModel, Field, EmailStr
from uuid import UUID



class UserCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    email: EmailStr = Field(min_length=9, max_length=50)
    password: str = Field(min_length=8, max_length=75)
    username: str = Field(min_length=1, max_length=50)

class User(BaseModel):
    username: str = Field(min_length=1, max_length=50)

class Post(BaseModel):
    description: str = Field(min_length=15, max_length=250)
    

