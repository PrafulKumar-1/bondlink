from pydantic import BaseModel, EmailStr
from typing import Optional

class AdminUserCreate(BaseModel):
    email: EmailStr
    password: str
    blockchain_address: Optional[str] = None