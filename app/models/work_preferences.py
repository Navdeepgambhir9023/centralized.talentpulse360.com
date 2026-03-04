"""Pydantic schemas for candidate work preferences.

Defines request and response models for work preference management.
"""

from datetime import date, datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class UpdateWorkPreferencesRequest(BaseModel):
    """Request body for updating work preferences."""

    willing_to_relocate: Optional[bool] = None
    work_location_preferences: Optional[list[dict[str, Any]]] = None
    employment_types: Optional[list[str]] = None
    work_arrangement: Optional[list[str]] = None
    work_timing: Optional[list[str]] = None
    work_permit_status: Optional[str] = None
    work_authorization_countries: Optional[list[dict[str, Any]]] = None
    start_date: Optional[date] = None
    notice_period_days: Optional[int] = Field(None, ge=0)
    available_immediately: Optional[bool] = None
    compensation: Optional[dict[str, Any]] = None
    current_location: Optional[dict[str, Any]] = None
    open_to_travel: Optional[bool] = None
    max_travel_percentage: Optional[float] = Field(None, ge=0, le=100)


class WorkPreferencesResponse(BaseModel):
    """Work preferences data returned in API responses."""

    public_id: str
    candidate_public_id: str
    willing_to_relocate: Optional[bool] = None
    work_location_preferences: list[dict[str, Any]] = Field(default_factory=list)
    employment_types: list[str] = Field(default_factory=list)
    work_arrangement: list[str] = Field(default_factory=list)
    work_timing: list[str] = Field(default_factory=list)
    work_permit_status: Optional[str] = None
    work_authorization_countries: list[dict[str, Any]] = Field(default_factory=list)
    start_date: Optional[date] = None
    notice_period_days: Optional[int] = None
    available_immediately: bool = False
    compensation: Optional[dict[str, Any]] = None
    current_location: Optional[dict[str, Any]] = None
    open_to_travel: Optional[bool] = None
    max_travel_percentage: Optional[float] = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
