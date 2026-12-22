from fastapi import FastAPI
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional
from random import randrange

app = FastAPI()

# Temporary Database, save in memory
# {title, content, id: int (guid)}
POSTS = []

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
    return {'data': POSTS}

@app.post('/posts')
def create_posts(new_post: Post):
    post_dict = new_post.model_dump()
    post_dict['id'] = randrange(0, 1000000000)
    POSTS.append(post_dict)
    return {'data': post_dict}
