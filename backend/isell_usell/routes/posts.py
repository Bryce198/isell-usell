from ..schemas.schemas import Post, PostCreate
from ..db import get_database
from fastapi import HTTPException, APIRouter, status, Response, Depends
from typing import Annotated
from psycopg import Connection


router = APIRouter(
    prefix="/posts",
    tags=["posts"],
)

@router.get("/", response_model=list[Post], status_code=status.HTTP_200_OK)
def get_posts(conn: Annotated[Connection, Depends(get_database)]):
    with conn.cursor() as cursor:
        cursor.execute(
            """SELECT * FROM public.posts"""
        )

        posts = cursor.fetchall()

    if not posts:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error: Could not retrieve the posts"
        )

    return posts

@router.post("/", response_model=Post, status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate):
   pass