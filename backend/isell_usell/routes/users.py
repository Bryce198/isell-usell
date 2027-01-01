from ..schemas.schemas import User, UserCreate
from ..utils import hash_password, verify_password
from ..db import get_database
from fastapi import APIRouter, HTTPException, Depends, status, Response
from typing import Annotated
from psycopg import Connection

router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.get("/", response_model=list[User], status_code=status.HTTP_200_OK)
def get_users(conn: Annotated[Connection, Depends(get_database)]):
    with conn.cursor() as cursor:
        cursor.execute(
           """SELECT id, username, date_created FROM public.users""" 
        )
        
        users = cursor.fetchall()

    if not users:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error: Could not obtain users"
        )

    return users

@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, conn: Annotated[Connection, Depends(get_database)]):
    hashed_password = hash_password(user.password)

    with conn.cursor() as cursor:
       cursor.execute(
           """INSERT INTO public.users (first_name, last_name, email, password, username) 
           VALUES (%s, %s, %s, %s, %s) 
           RETURNING id, username, date_created""",
           (user.first_name, user.last_name, user.email, hashed_password, str(user.username))
        )

       created_user = cursor.fetchone()
    
    conn.commit()

    if created_user is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error: Could not create the user"
        )


    return created_user