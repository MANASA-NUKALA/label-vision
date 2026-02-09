"""Pydantic schemas for request/response validation"""
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List, Dict, Any

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Authentication schemas
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    user: UserResponse

class LoginRequest(BaseModel):
    email: str
    password: str

class SignupRequest(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: Optional[str] = None

class TokenRefreshRequest(BaseModel):
    refresh_token: str

# User settings schemas
class UserSettingsResponse(BaseModel):
    voice_enabled: bool
    dark_mode: bool
    language: str
    
    class Config:
        from_attributes = True

class UserSettingsUpdate(BaseModel):
    voice_enabled: Optional[bool] = None
    dark_mode: Optional[bool] = None
    language: Optional[str] = None

# Scan schemas
class ScanBase(BaseModel):
    scan_type: Optional[str] = "manual"
    confidence_score: Optional[int] = None

class ScanCreate(ScanBase):
    image_path: str
    image_url: Optional[str] = None

class ScanResponse(ScanBase):
    id: int
    user_id: int
    image_path: str
    image_url: Optional[str]
    extracted_text: Optional[str]
    analysis_result: Optional[Dict[str, Any]]
    processing_time: Optional[int]
    status: str
    error_message: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ScanDetailResponse(ScanResponse):
    updated_at: datetime

# Scan history schemas
class ScanHistoryBase(BaseModel):
    title: Optional[str] = None
    tags: Optional[List[str]] = None
    is_starred: Optional[bool] = False

class ScanHistoryResponse(ScanHistoryBase):
    id: int
    scan_id: int
    thumbnail_url: Optional[str]
    quick_summary: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Upload schemas
class UploadResponse(BaseModel):
    url: str
    mimeType: Optional[str] = None

class FileUploadResponse(BaseModel):
    message: str
    file_path: str
    url: str
    size: int

# Presign response
class PresignResponse(BaseModel):
    secureSignature: str
    secureExpire: str
