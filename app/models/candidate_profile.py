"""Pydantic schemas for candidate profile operations.

Defines request and response models for the /candidates/{id}/profile endpoints.
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class UpdateProfileRequest(BaseModel):
    """Request body for updating a candidate profile."""

    headline: Optional[str] = None
    summary: Optional[str] = None
    education: Optional[list[dict[str, Any]]] = None
    experience_summary: Optional[list[dict[str, Any]]] = None
    certifications: Optional[list[dict[str, Any]]] = None
    languages: Optional[list[dict[str, Any]]] = None
    portfolio_urls: Optional[list[str]] = None


class CandidateProfileResponse(BaseModel):
    """Profile data returned in API responses."""

    public_id: str
    candidate_public_id: str
    headline: Optional[str] = None
    summary: Optional[str] = None
    education: list[dict[str, Any]] = Field(default_factory=list)
    experience_summary: list[dict[str, Any]] = Field(default_factory=list)
    certifications: list[dict[str, Any]] = Field(default_factory=list)
    languages: list[dict[str, Any]] = Field(default_factory=list)
    portfolio_urls: list[str] = Field(default_factory=list)
    profile_completeness: float = 0.0
    created_at: datetime
    updated_at: datetime
