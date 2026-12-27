# Python API Documentation

Used "pip install fastapi[all]" to install FastAPI and all its dependencies.  A lot of the dependencies are optional and only needed for specific features like database support, authentication, or background tasks.

To run a FastAPI application, you typically create a Python file (e.g., `main.py`) with your API routes and then use the `uvicorn` server to run it:

```bash
uvicorn main:app --reload
```

`main` was due to the file was named `main.py`.  The `app` comes from the object created in that file, typically something like `app = FastAPI()`.
*** Update: If we wanted to move the `main.py` file into a subdirectory like `app`, we would need to adjust the `uvicorn` command accordingly, as shown above with `uvicorn app.main:app --reload`. ***
The `__init__.py` file is used to mark a directory as a Python package.  This way, main.py can be imported as a module from that package, allowing you to structure your application into multiple files and directories while still being able to run it with `uvicorn`.

Uvicorn also doesn't read .env files by default.  If you want to load environment variables from an `.env` file, you can use `--env-file` followed by the path to your `.env` file:

```bash
uvicorn main:app --reload --env-file .env
```

Alternatively, you can use the dotenv package to load environment variables from a `.env` file within your Python code. Reference [db.py](db.py) for an example of how to use it.

Decorator structure:
```
@app.<header>(<path>)
```

Note, if you were to use the same path for the same HTTP method, FastAPI will take the priority of the highest defined route in the .py file.  Avoid defining multiple routes with the same path and method combination. Only define the same path for different HTTP methods if necessary.

**Remember: The order of route definitions matters. FastAPI will prioritize the first matching route it finds for a given path and HTTP method.**

To identify documentation for existing routes, FastAPI automatically generates interactive API documentation. You can access it by running your FastAPI application and navigating to:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

These interfaces allow you to explore and test your API endpoints directly from the browser.
