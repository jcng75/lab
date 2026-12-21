# Python API Documentation

Used "pip install fastapi[all]" to install FastAPI and all its dependencies.  A lot of the dependencies are optional and only needed for specific features like database support, authentication, or background tasks.

To run a FastAPI application, you typically create a Python file (e.g., `main.py`) with your API routes and then use the `uvicorn` server to run it:

```bash
uvicorn main:app --reload
```

`main` was due to the file was named `main.py`.  The `app` comes from the object created in that file, typically something like `app = FastAPI()`.
