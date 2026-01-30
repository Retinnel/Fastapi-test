from pydantic import BaseModel, PositiveInt
from typing import Optional


class ToDoTask(BaseModel):
    id: PositiveInt | None = None
    name: str
    description: str = "No description"
    completed: bool = False
