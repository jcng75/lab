import os
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import Boolean, Column, Integer, String, create_engine, select
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Session


load_dotenv(Path(__file__).resolve().parent.parent / '.env')


class Base(DeclarativeBase):
    pass


class Post(Base):
    __tablename__ = 'posts'

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    published = Column(Boolean, nullable=False, default=True)


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    published: bool

database_url = URL.create(
    'postgresql+psycopg2',
    username=os.environ['DATABASE_USERNAME'],
    password=os.environ['DATABASE_PASSWORD'],
    host='localhost',
    database='fastapi',
)

engine = create_engine(database_url)

def get_session():
    with Session(engine) as session:
        yield session

Base.metadata.create_all(engine)

app = FastAPI()

@app.get('/')
def root():
    return {'hello': 'world'}

@app.get('/posts', response_model=list[PostResponse])
def get_posts(session: Annotated[Session, Depends(get_session)]) -> list[Post]:
    return list(session.scalars(select(Post)).all())

@app.get('/posts/{id}', response_model=PostResponse)
def get_post(id: int, session: Annotated[Session, Depends(get_session)]) -> Post:
    post = session.get(Post, id)
    if post is None:
        raise HTTPException(status_code=404, detail=f'No post could be found for id {id}')
    return post
