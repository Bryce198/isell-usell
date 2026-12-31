from fastapi import FastAPI, status, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .routes import posts, users
from .db import get_database


app = FastAPI()

origins = ['*']

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_headers=['*'],
    allow_methods=['*'],
)

get_database()

@app.get('/', status_code=status.HTTP_200_OK)
def get_home():
    return {'Message': 'Welcome To the App'}

app.include_router(posts.router)
app.include_router(users.router)