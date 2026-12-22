from fastapi import FastAPI
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

class Post(BaseModel):
    title: str
    content: str
    published: bool = True # Default value
    # rating: Optional[int] = None   # No longer being used - old style
    rating: int | None = None

@app.get('/')
def root():
    return {'Hello': 'World'}

@app.get('/posts')
def get_posts():
    return {'data': 'This is your posts'}

@app.post('/posts')
def create_posts(new_post: Post):
    # Logic to actually create the post
    print(new_post.published)
    print(new_post.model_dump())
    return {'data': 'new_post'}
