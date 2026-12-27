from fastapi import FastAPI, Response, status, HTTPException
from pydantic import BaseModel, ConfigDict
from . import db
from psycopg2.extras import RealDictCursor

app = FastAPI()
conn = db.get_new_connection()

class Post(BaseModel):
    title: str
    content: str
    published: bool = True # Default value

# Updates existing posts
class Update(BaseModel):
    model_config = ConfigDict(extra='forbid')
    title: str | None = None
    content: str | None = None
    published: bool | None = None

def ensure_connection() -> None:
    global conn
    try:
        with conn.cursor() as curr:
            curr.execute('SELECT 1;')
        conn.rollback()
    except Exception as e:
        conn.close()
        conn = db.get_new_connection()

def _find_post(id) -> dict | None:
    ensure_connection()
    post = None
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as curr:
            curr.execute('SELECT * FROM posts WHERE id=%s;', (id,))
            post = curr.fetchone()
    except Exception as e:
        print(f'Error when processing: {e}')
    return post

@app.get('/')
def root():
    return {'Hello': 'World'}

@app.get('/posts')
def get_posts(response: Response):
    ensure_connection()
    data = None
    try:
        with conn, conn.cursor(cursor_factory=RealDictCursor) as curr:
            curr.execute('SELECT * FROM posts;')
            data = curr.fetchall()
    except Exception as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        print(f'Error when processing: {e}')

    return {'data': data}

# id is a path parameter
@app.get('/posts/{id}')
def get_post(id: int, response: Response):
    post = _find_post(id)

    if post:
        return {'data': post}
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f'Post could not be found for id {id}.') # Simplified version

@app.post('/posts', status_code=status.HTTP_201_CREATED)
def create_posts(new_post: Post):
    ensure_connection()
    post_dict = new_post.model_dump()
    with conn, conn.cursor(cursor_factory=RealDictCursor) as curr:
        curr.execute('INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING *;', (post_dict['title'], post_dict['content'], post_dict['published']))
        data = curr.fetchone()
        return {'data': data}

@app.delete('/posts/{id}', status_code=status.HTTP_200_OK)
def delete_posts(id: int):
    post = _find_post(id)
    if post:
        with conn, conn.cursor(cursor_factory=RealDictCursor) as curr:
            curr.execute('DELETE FROM posts WHERE id = %s RETURNING *;', (id,))
            deleted = curr.fetchone()
            return {'content_deleted': deleted}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail=f'No post could be found for id {id}')

@app.put('/posts/{id}', status_code=status.HTTP_200_OK)
def update_posts(id: int, new_post: Post):
    post = _find_post(id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f'No post could be found for id {id}')

    new_post_dict = new_post.model_dump()
    with conn, conn.cursor(cursor_factory=RealDictCursor) as curr:
        curr.execute(
            """
            UPDATE posts
            SET title = %s,
                content = %s,
                published = %s
            WHERE id = %s
            RETURNING *
            """,
            (new_post_dict.get('title'), new_post_dict.get('content'), new_post_dict.get('published'), id),
        )
        updates = curr.fetchone()

    return {'values_changed': updates}

@app.patch('/posts/{id}', status_code=status.HTTP_200_OK)
def update_posts(id: int, update: Update):
    post = _find_post(id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f'No post could be found for id {id}')

    changes = update.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                            detail=f'No fields provided')
    if any(val is None for val in changes.values()):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                            detail=f'Values provided cannot be set to null')

    with conn, conn.cursor(cursor_factory=RealDictCursor) as curr:
        curr.execute(
            """
            UPDATE posts
            SET title = COALESCE(%s, title),
                content = COALESCE(%s, content),
                published = COALESCE(%s, published)
            WHERE id = %s
            RETURNING *
            """,
            (changes.get('title'), changes.get('content'), changes.get('published'), id),
        )
        updates = curr.fetchone()

    return {'values_changed': updates}
