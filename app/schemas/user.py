from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field

from app.models.models import UserRole


class UserRegistrationRequest(BaseModel):
    """Schema for user registration request."""

    name: str = Field(..., min_length=1, max_length=120, description="Full name of the user")
    email: EmailStr = Field(..., description="Unique email address")
    phone: Optional[str] = Field(None, max_length=30, description="Contact phone number")
    password: str = Field(..., min_length=8, description="Password (minimum 8 characters)")
    role: Literal[UserRole.CUSTOMER, UserRole.SUPPLIER] = Field(
        UserRole.CUSTOMER,
        description="User role (CUSTOMER or SUPPLIER only)",
    )


class LoginRequest(BaseModel):
    """Schema for login request."""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class TokenResponse(BaseModel):
    """Schema for token response."""

    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")


class UserResponse(BaseModel):
    """Schema for user response (safe for public API)."""

    id: int
    name: str
    email: str
    phone: Optional[str] = None
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
