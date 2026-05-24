import uuid
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict

# Shared properties
class UserBase(BaseModel):
    email: EmailStr
    is_active: Optional[bool] = True
    is_superuser: Optional[bool] = False

# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str

# Properties to receive via API on update
class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None

# Additional properties to return via API
class UserResponse(UserBase):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)

# Schema for email/password login
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Token response model containing access and refresh tokens
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

# Token payload schema for signature decoding
class TokenPayload(BaseModel):
    sub: Optional[str] = None # holds user ID as string
    type: Optional[str] = None # "access" or "refresh"

# Password recovery schema
class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str
