from pydantic import BaseModel


class Item(BaseModel):
    name: str


class UserDB(BaseModel):
    username: str
    password: str
