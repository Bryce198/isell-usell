from ..schemas.schemas import Post, PostCreate, PostUpdate
from ..db import get_database
from fastapi import HTTPException, APIRouter, status, Depends, Response
from typing import Annotated
from psycopg import Connection
from uuid import UUID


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
def create_post(post: PostCreate, conn: Annotated[Connection, Depends(get_database)]):
    with conn.cursor() as cursor:
       cursor.execute(
           """INSERT INTO public.posts (title, content, photo) 
           VALUES (%s, %s, %s) 
           RETURNING *""",
           (post.title, post.content, post.photo)
       )

       created_post = cursor.fetchone()

    conn.commit()

    if created_post is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error: Could not create post"
        )

    return created_post

@router.put(f"/{id}", response_model=Post, status_code=status.HTTP_200_OK)
def update_post(id: UUID, post: PostUpdate, conn: Annotated[Connection, Depends(get_database)]):
    with conn.cursor() as cursror:
        cursror.execute(
            """UPDATE public.posts
            SET title = %s, content = %s, photo = %s
            WHERE id = %s
            RETURNING *""",
            (post.title, post.content, post.photo, id)
        )

        updated_post = cursror.fetchone()

    conn.commit()

    if updated_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: Could not find the requested post {id}"
        )

    return updated_post

@router.delete(f"/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: UUID, conn: Annotated[Connection, Depends(get_database)]):
    with conn.cursor() as cursor:
        cursor.execute(
            """DELETE FROM public.posts
            WHERE id = %s
            RETURNING *""",
            (id,)
        )

        deleted_post = cursor.fetchone()

        if deleted_post is not None:
            conn.commit()

    if deleted_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: Could not delete the post with id {id}."
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)