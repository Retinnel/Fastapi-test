# main.py
import logging
import asyncio
from typing import Annotated, List
import asyncpg
from fastapi import HTTPException

from fastapi import FastAPI, Header, Depends
from fastapi.responses import FileResponse
from app.security import create_jwt_token, get_user_from_token

from app.config import load_config
from app.logger import logger

from app.models.user import User, BasicUser
from app.models.feedback import Feedback
from app.models.user_create import UserCreate
from app.models.common_headers import CommonHeaders
from app.models.item import Item, UserDB
from app.models.ToDo import ToDoTask
from app.database import get_db_connection

app = FastAPI()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
config = load_config()
if config.debug:
    app.debug = True
else:
    app.debug = False


user = User(name="John Doe", id="1", age=18)
fake_db = [
    {"username": "Vasya", "user_info": "любит колбасу"},
    {"username": "Katya", "user_info": "любит петь"},
]
feedback_db = []
fake_users_db = []


@app.get("/")
async def root(user_agent: str = Header()):
    logger.info("Handling request to root endpoint")
    return {"User-Agent": user_agent}


@app.get("/custom")
def read_custom_message():
    return {"message": "This is a custom message!"}


@app.get("/db")
def get_db_info():
    logger.info(f"Connecting to database: {config.db.database_url}")
    return {"database_url": config.db.database_url}


@app.get("/user")
def get_user_info():
    logger.info(f"Sending user info...")
    json_str = user.model_dump_json()
    return json_str


@app.get("/users/{user_id}")
async def get_user_by_id(user_id: int):
    return {
        "user_id": user_id,
        "message": f"Информация про пользователя с id {user_id}",
    }


@app.get("/users")
def get_all_users():
    return fake_db


@app.get("/feedbacks")
async def get_all_feedbacks():
    return feedback_db


@app.get("/get_created_users")
async def get_created_users():
    return fake_users_db


@app.get("/headers", response_model=CommonHeaders)
async def get_headers(headers: Annotated[CommonHeaders, Header()]):
    return headers


@app.get("/info")
async def get_info_headers(headers: Annotated[CommonHeaders, Header()]):
    return {"message": "Ваши заголовки обработаны!", "headers": headers}


@app.get("/getdb", response_model=List[UserDB])
async def get_db_info(db: asyncpg.Connection = Depends(get_db_connection)):
    rows = await db.fetch(("""
                     SELECT * FROM users
                     """))
    users = [dict(row) for row in rows]
    return users


@app.get("/todo-get-all-tasks", response_model=List[ToDoTask])
async def get_all_tasks(db: asyncpg.Connection = Depends(get_db_connection)):
    rows = await db.fetch(("""
                     SELECT * FROM todo
                     """))
    tasks = [dict(row) for row in rows]
    return tasks


@app.get("/todo-get-task/{taskid}", response_model=ToDoTask)
async def get_task_by_id(taskid: int, db: asyncpg.Connection = Depends(get_db_connection)):
    row = await db.fetchrow("SELECT * FROM todo WHERE id = $1", taskid)

    if row is None:
        raise HTTPException(status_code=404, detail=f"Task with id {taskid} not found")

    # Преобразуем Row в словарь, затем в Pydantic модель
    task_dict = dict(row)
    task = ToDoTask(**task_dict)
    return task


@app.post("/send_feedback")
async def send_feedback(feedback: Feedback):
    feedback_db.append({"name": feedback.name, "message": feedback.message})
    return f"Фидбек получен, спасибо, {feedback.name}"


@app.post("/add_user")
async def add_user(postuser: User):
    fake_db.append({"id": postuser.id, "username": postuser.name, "age": postuser.age})
    return {"message": "Юзер успешно добавлен в базу данных"}


@app.post("/check-user")
def check_user_age(postuser: User):
    return {"name": postuser.name, "age": postuser.age, "is_adult": postuser.age >= 18}


@app.post("/create_user", response_model=UserCreate)
async def create_user(usercreate: UserCreate):
    fake_users_db.append(
        {
            "username": usercreate.name,
            "email": usercreate.email,
            "age": usercreate.age,
            "is_subscribed": usercreate.is_subscribed,
        }
    )
    return usercreate


@app.post("/items")
async def create_item(item: Item, db: asyncpg.Connection = Depends(get_db_connection)):
    await db.execute(
        """
        INSERT INTO items(name) VALUES($1)
    """,
        item.name,
    )
    return {"message": "Item added successfully!"}


@app.post("/register")
async def create_user(userdb: UserDB, db: asyncpg.Connection = Depends(get_db_connection)):
    await db.execute(
        """
                     INSERT INTO users(username, password) VALUES($1, $2)
                     """,
        userdb.username,
        userdb.password,
    )
    return {"message": "User created!"}


@app.post("/todo-add-task")
async def create_item(task: ToDoTask, db: asyncpg.Connection = Depends(get_db_connection)):
    await db.execute(
        """
        INSERT INTO todo(name, description) VALUES($1, $2)
    """,
        task.name,
        task.description,
    )
    return {"message": "Task added successfully!"}


@app.post("/todo-change-completion")
async def create_item(task: ToDoTask, db: asyncpg.Connection = Depends(get_db_connection)):
    await db.execute(
        """
        UPDATE todo SET completed = $1 WHERE name = $2
    """,
        task.completed,
        task.name,
    )
    return {"message": "Task completion changed successfully!"}
