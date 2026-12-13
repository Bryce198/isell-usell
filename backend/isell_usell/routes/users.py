from ..schemas.schemas import User, UserCreate
from fastapi import APIRouter, HTTPException, Depends, status, Response
import uuid

router = APIRouter(
    prefix="/users",
    tags=["users"]
)

users = [
    {
        "first_name": "Brad",
        "last_name": "Thomas",
        "email": "bradthomas@gmail.com",
        "password": "P@ssw0rd1234",
        "username": "thomas14brad",
    },
    {
        "first_name": "Jedd",
        "last_name": "Ichobod",
        "email": "jdichobod12@gmail.com",
        "password": "P@ssw0rd1234",
        "username": "jedi345",
    },
]

for user in users:
    user["id"] = str(uuid.uuid4())

@router.get("/", response_model=list[User], status_code=status.HTTP_200_OK)
def get_users():
    return users