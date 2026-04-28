from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


# Auth requests

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    mfa_code: str


# Auth responses

class RegisterResponse(BaseModel):
    message: str
    user_id: int
    mfa_secret: str
    mfa_uri: str


class LoginResponse(BaseModel):
    message: str
    user_id: int
    username: str


# Encounter upload response

class EncounterUploadResponse(BaseModel):
    message: str
    encounter_id: int
    image_path: str | None
    lat: float
    lon: float
    notes: str | None


# Core response structures

class PredictionResponse(BaseModel):
    species_name: str
    confidence: float


class RescueResponse(BaseModel):
    id: int
    name: str
    email: str
    lat: float
    lon: float
    distance_km: float


class EncounterAnalysisResponse(BaseModel):
    encounter_id: int
    predictions: List[PredictionResponse]

    anomaly_flag: bool
    anomaly_score: Optional[float] = None

    spatial_status: Optional[str] = None
    gbif_density: Optional[float] = None
    unusualness_score: Optional[float] = None

    decision_label: Optional[str] = None
    decision_reason: Optional[str] = None

    rescues: List[RescueResponse]


# User history / profile

class EncounterHistoryItem(BaseModel):
    encounter_id: int
    image_path: Optional[str] = None
    lat: float
    lon: float
    created_at: datetime

    decision_label: Optional[str] = None
    decision_reason: Optional[str] = None

    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    encounters: List[EncounterHistoryItem] = []

    class Config:
        from_attributes = True