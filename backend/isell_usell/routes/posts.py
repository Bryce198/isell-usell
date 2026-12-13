from ..schemas.schemas import Post, PostCreate
from fastapi import HTTPException, APIRouter, status, Response, Depends
import uuid

router = APIRouter(
    prefix="/posts",
    tags=["posts"],
)

posts = [
    {
        "title": "First Post",
        "content": "This is my first post, please buy my clothes",
        "photo": "Photo URL",
    },
]

for post in posts:
    post["id"] = str(uuid.uuid4())

@router.get("/", response_model=list[Post], status_code=status.HTTP_200_OK)
def get_posts():
    return posts