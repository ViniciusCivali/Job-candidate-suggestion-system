from datetime import datetime, date
from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, ConfigDict
from .models import WorkModeEnum, SeniorityEnum

# --- Users Schemas ---


class UserBase(BaseModel):
    full_name: str
    email: str
    phone: Optional[str] = None
    location_city: Optional[str] = None
    location_state: Optional[str] = None
    location_country: Optional[str] = None
    open_to_relocate: bool
    work_mode_pref: WorkModeEnum
    seniority_pref: SeniorityEnum
    salary_expect_min: Optional[Decimal] = None
    salary_expect_max: Optional[Decimal] = None
    currency: Optional[str] = None
    availability_dt: Optional[date] = None
    years_experience: Optional[Decimal] = None
    profile_text: Optional[str] = None


class UserRead(UserBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- Opportunity Schemas ---

class OpportunityBase(BaseModel):
    title: str
    company_name: Optional[str] = None
    work_mode: WorkModeEnum
    seniority: SeniorityEnum
    location_city: Optional[str] = None
    location_state: Optional[str] = None
    location_country: Optional[str] = None
    rate_min: Optional[Decimal] = None
    rate_max: Optional[Decimal] = None
    currency: Optional[str] = None
    description_text: Optional[str] = None
    is_active: bool


class OpportunityRead(OpportunityBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- Schema para Recomendação (Opção Avançada) ---

class OpportunityRecommendation(OpportunityRead):
    similarity_score: float
    model_config = ConfigDict(from_attributes=True)

# --- Schema para Recomendação de Candidatos ---


class CandidateRecommendation(UserRead):
    similarity_score: float
    model_config = ConfigDict(from_attributes=True)
