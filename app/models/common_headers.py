from pydantic import BaseModel


class CommonHeaders(BaseModel):
    content_type: str | None = None
    user_agent: str | None = None
    accept_language: str | None = None
    authorization: str | None = None
    accept: str | None = None
    cookie: str | None = None
