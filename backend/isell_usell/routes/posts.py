from ..schemas.schemas import Post, PostCreate
from fastapi import HTTPException, APIRouter, status, Response, Depends
import uuid
from datetime import date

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
    post["user_id"] = str(uuid.uuid4())
    post["date_created"] = str(date.today())

@router.get("/", response_model=list[Post], status_code=status.HTTP_200_OK)
def get_posts():
    return posts

@router.post("/", response_model=Post, status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate):
    if post is None:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, 
                             detail="Error: Could not process request")

    post_dict = dict(post)

    post_dict["id"] = str(uuid.uuid4())
    post_dict["user_id"] = str(uuid.uuid4())
    post_dict["date_created"] = str(date.today())

    posts.append(post_dict)

    return post_dict

