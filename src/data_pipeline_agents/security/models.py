"""
Security models for Data Pipeline Agents
"""

from typing import List, Optional
from pydantic import BaseModel

class User(BaseModel):
    username: str
    role: str = "user"
    permissions: List[str] = []
    is_active: bool = True

class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "user"

class UserInDB(User):
    hashed_password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    username: str

class TokenData(BaseModel):
    username: Optional[str] = None