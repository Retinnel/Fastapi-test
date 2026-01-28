from pydantic import BaseModel


class User(BaseModel):
    name: str
    id: int
    age: int


class BasicUser(BaseModel):
    username: str
    password: str
