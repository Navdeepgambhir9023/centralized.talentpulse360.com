"""Pydantic schemas for candidate CRUD operations.

Defines request and response models for the /candidates endpoints.
Internal BIGINT ids are never exposed — only public_id.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class CreateCandidateRequest(BaseModel):
    """Request body for creating a new candidate."""

    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone_numbers: list[str] = Field(default_factory=list)
    timezone: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    linkedin_url: Optional[str] = None
    source: Optional[str] = None
    org_id: Optional[str] = None


class UpdateCandidateRequest(BaseModel):
    """Request body for updating candidate fields."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone_numbers: Optional[list[str]] = None
    timezone: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    linkedin_url: Optional[str] = None
    do_not_call: Optional[bool] = None
    onboarding_completed: Optional[bool] = None
    onboarding_step: Optional[str] = None


class CandidateResponse(BaseModel):
    """Candidate data returned in API responses."""

    public_id: str
    name: str
    email: str
    phone_numbers: list[str] = Field(default_factory=list)
    timezone: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    linkedin_url: Optional[str] = None
    is_active: bool = True
    do_not_call: bool = False
    onboarding_completed: bool = False
    onboarding_step: Optional[str] = None
    source: Optional[str] = None
    total_applications: int = 0
    created_at: datetime
    updated_at: datetime


class MergeCandidateRequest(BaseModel):
    """Request body for merging a duplicate into the target candidate."""

    duplicate_public_id: str = Field(
        ..., description="Public ID of the candidate to merge into the target",
    )
    merge_strategy: str = Field(
        default="keep_target",
        description="Strategy: keep_target or keep_newest",
    )
