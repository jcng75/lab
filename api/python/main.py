from fastapi import FastAPI, Response, status, HTTPException
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional
from random import randrange

app = FastAPI()

# Temporary Database, save in memory
# {title, content, id: int (guid)}
POSTS = [{'title': 'test data', 'content': 'data info', 'published': False, 'rating': 10, 'id': 5}]

class Post(BaseModel):
    title: str
    content: str
    published: bool = True # Default value
    # rating: Optional[int] = None   # No longer being used - old style
    rating: int | None = None

@app.get('/')
def root():
    return {'Hello': 'World'}

def _find_post(posts: list[dict], id: int) -> dict | None:
    for index, post in enumerate(posts):
        if post.get('id', None) == id:
            return (index, post)
    return (None, None)

@app.get('/posts')
def get_posts():
    return {'data': POSTS}

# id is a path parameter
@app.get('/posts/{id}')
def get_post(id: int, response: Response):
    index, post = _find_post(POSTS, id)
    if post:
        return {'data': post}
    else:
        # response.status_code = status.HTTP_404_NOT_FOUND # Update the status code response
        # return {'detail': f'Post could not be found for id {id}.'}
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f'Post could not be found for id {id}.') # Simplified version

@app.post('/posts', status_code=status.HTTP_201_CREATED)
def create_posts(new_post: Post):
    post_dict = new_post.model_dump()
    post_dict['id'] = randrange(0, 1000000000)
    POSTS.append(post_dict)
    return {'data': post_dict}

# Typically for deletes, we don't want to return content if we don't experience errors, hence 204
@app.delete('/posts/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_posts(id: int):
    index, post = _find_post(POSTS, id)
    if post:
        POSTS.pop(index)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail=f'No post could be found for id {id}')

@app.put('/posts/{id}', status_code=status.HTTP_200_OK)
def update_posts(id: int, new_post: Post):
    index, post = _find_post(POSTS, id)
    if post:
        POSTS[index] = new_post.model_dump()
        return {'data': f'Successfully updated: {new_post}'}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail=f'No post could be found for id {id}')
