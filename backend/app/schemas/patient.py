from pydantic import BaseModel, Field, EmailStr, validator
from datetime import date, datetime
from typing import Optional
from enum import Enum
import uuid


class SexEnum(str, Enum):
    """Sex enumeration."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class PatientBase(BaseModel):
    """Base patient schema with common fields."""
    first_name: str = Field(..., min_length=1, max_length=255)
    last_name: str = Field(..., min_length=1, max_length=255)
    date_of_birth: date
    sex: SexEnum
    phone_number: str = Field(..., min_length=10, max_length=20)
    street_address: str = Field(..., min_length=1, max_length=255)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=2, max_length=2)
    zip_code: str = Field(..., min_length=5, max_length=10)

    @validator('first_name', 'last_name')
    def strip_whitespace(cls, v):
        """Strip whitespace from names."""
        return v.strip() if v else v


class PatientCreate(PatientBase):
    """Schema for creating a new patient."""
    apartment_suite: Optional[str] = Field(None, max_length=50)
    email: Optional[EmailStr] = None
    insurance_provider: Optional[str] = Field(None, max_length=255)
    insurance_member_id: Optional[str] = Field(None, max_length=255)
    preferred_language: Optional[str] = Field(None, max_length=50)
    emergency_contact_name: Optional[str] = Field(None, max_length=255)
    emergency_contact_phone: Optional[str] = Field(None, max_length=20)


class PatientUpdate(BaseModel):
    """Schema for updating an existing patient."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=255)
    last_name: Optional[str] = Field(None, min_length=1, max_length=255)
    date_of_birth: Optional[date] = None
    sex: Optional[SexEnum] = None
    phone_number: Optional[str] = Field(None, min_length=10, max_length=20)
    street_address: Optional[str] = Field(None, min_length=1, max_length=255)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    state: Optional[str] = Field(None, min_length=2, max_length=2)
    zip_code: Optional[str] = Field(None, min_length=5, max_length=10)
    apartment_suite: Optional[str] = Field(None, max_length=50)
    email: Optional[EmailStr] = None
    insurance_provider: Optional[str] = Field(None, max_length=255)
    insurance_member_id: Optional[str] = Field(None, max_length=255)
    preferred_language: Optional[str] = Field(None, max_length=50)
    emergency_contact_name: Optional[str] = Field(None, max_length=255)
    emergency_contact_phone: Optional[str] = Field(None, max_length=20)


class PatientResponse(PatientBase):
    """Schema for patient API responses."""
    patient_id: uuid.UUID
    apartment_suite: Optional[str]
    email: Optional[str]
    insurance_provider: Optional[str]
    insurance_member_id: Optional[str]
    preferred_language: Optional[str]
    emergency_contact_name: Optional[str]
    emergency_contact_phone: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class APIResponse(BaseModel):
    """Standard API response wrapper."""
    success: bool
    data: Optional[dict] = None
    message: str = ""
    error: Optional[dict] = None


class PatientsListResponse(BaseModel):
    """Response for patient list endpoints."""
    success: bool
    data: list[PatientResponse]
    message: str = ""
    total: int = 0


class PatientDetailResponse(BaseModel):
    """Response for single patient retrieval."""
    success: bool
    data: Optional[PatientResponse] = None
    message: str = ""
    error: Optional[dict] = None
