from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


class DeleteAccountRequest(BaseModel):
    confirm_email: str
    password: str


class NewsCreate(BaseModel):
    title: str
    description: str
    url: str
    image: str
    source: str


class NewsResponse(BaseModel):
    id: int
    title: str
    description: str
    url: str
    image: str
    source: str
    published_at: datetime

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    content: str
    user_id: int
    news_id: int


class CommentResponse(BaseModel):
    id: int
    content: str
    user_id: int
    news_id: int
    created_at: datetime
    user_email: str = ""

    class Config:
        from_attributes = True


class CommentCreateForm(BaseModel):
    content: str
    news_id: int