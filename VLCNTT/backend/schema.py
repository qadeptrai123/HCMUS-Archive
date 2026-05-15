from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class LoginRequest(BaseModel):
    email: str = Field(..., description="email of the user")
    password: str = Field(..., description="Password of the user")

class RegisterRequest(BaseModel):
    email: str = Field(..., description="email of the user")
    password: str = Field(..., description="Password of the user")
    display_name: Optional[str] = Field(None, description="Display name of the user")
    secret_code: str = Field(..., description="Product secret code for verification")

class UserData(BaseModel):
    uid: str = Field(..., description="Firebase user ID")
    email: str = Field(..., description="User email")
    display_name: Optional[str] = Field(None, description="Display name")
    secret_code: str = Field(..., description="Product secret code")
    created_at: Optional[str] = Field(None, description="Registration timestamp")

class LoginResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(..., description="Type of the token")
    
class ChangePasswordRequest(BaseModel):
    email: str = Field(..., description="email of the user")
    old_password: str = Field(..., description="Current password of the user")
    new_password: str = Field(..., description="New password for the user")
    
class TokenResponse(BaseModel):
    access_token: str = Field(..., description="Access token for the user")
    refresh_token: str = Field(..., description="Refresh token for the user")
    secret_code: Optional[str] = Field(None, description="User's product secret code")

class UserResponse(BaseModel):
    email: str = Field(..., description="email of the user")
    display_name: Optional[str] = Field(None, description="Display name of the user")
    photo_url: Optional[str] = Field(None, description="Photo URL of the user")
    uid: Optional[str] = Field(None, description="Unique identifier for the user")
    provider_id: Optional[str] = Field(None, description="Provider ID for the user")
    custom_claims: Optional[Dict[str, Any]] = Field(None, description="Custom claims for the user")

class UserSettingsRequest(BaseModel):
    default_portion: Optional[int] = Field(None, description="Default portion in seconds")

class UserSettingsResponse(BaseModel):
    email: str = Field(..., description="User email")
    default_portion: Optional[int] = Field(30, description="Default portion in seconds")
    updated_at: Optional[str] = Field(None, description="Last update timestamp")

class UserAccountRequest(BaseModel):
    display_name: Optional[str] = Field(None, description="Display name of the user")
    phone: Optional[str] = Field(None, description="Phone number of the user")

class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., description="Current password of the user")
    new_password: str = Field(..., description="New password for the user")
    
class Statistics(BaseModel):
    device_id: str = Field(..., description="Unique identifier for the device")
    year: int = Field(..., description="Year to filter")
    month: int = Field(..., description="Month to filter (1-12)")