from pydantic import BaseModel, EmailStr, ConfigDict
from enum import Enum 

class KycStatus(str, Enum):
    PENDING = "pending"
    VALIDATED = "validated"
    REJECTED = "rejected"

class KycUpdate(BaseModel):
    kyc_status: KycStatus

class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    is_admin: bool # <-- Add this line
    kyc_status: str
    
    model_config = ConfigDict(from_attributes=True)