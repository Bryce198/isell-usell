from ..schemas.schemas import User, UserCreate
from ..utils import hash_password, verify_password
from ..db import get_database
from fastapi import APIRouter, HTTPException, Depends, status, Response
import uuid
from datetime import date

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
    user["password"] = hash_password(user["password"])
    user["date_created"] = str(date.today())

@router.get("/", response_model=list[User], status_code=status.HTTP_200_OK)
def get_users(conn = Depends(get_database)):
    with conn.cursor() as cursor:
        cursor.execute(
           """SELECT id, username, date_created FROM public.users""" 
        )
        
        users = cursor.fetchall()

        if users is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Error: Could not obtain users"
            )

        return users

@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
   user.password = hash_password(user.password)
   user_dict = dict(user)
   user_dict["date_created"] = date.today()
   user_dict["id"] = uuid.uuid4()
   users.append(user_dict)

   return user_dict