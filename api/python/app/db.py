from psycopg2 import connect

import os
from dotenv import load_dotenv
from pathlib import Path

# api/python/app/db.py -> api/python/app/ -> api/python/.env
load_dotenv(Path(__file__).resolve().parent.parent / '.env')

def get_new_connection():
    connection_object = connect(
        dbname='fastapi',
        user=os.environ.get('DATABASE_USERNAME'),
        password=os.environ.get('DATABASE_PASSWORD'),
        host='localhost',
        port=5432
    )

    return connection_object
