"""Pydantic schemas for search and pool index query results.

Defines response models used by the ATS search endpoints.
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class SearchResultItem(BaseModel):
    """Single candidate search result from candidate_search_index."""

    public_id: str
    candidate_public_id: str
    resume_public_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    primary_role: Optional[str] = None
    skills: Optional[str] = None
    experience_years: Optional[float] = None
    current_location: Optional[str] = None
    headline: Optional[str] = None
    last_indexed_at: datetime


class PoolResultItem(BaseModel):
    """Single candidate pool result from candidate_pool_index."""

    public_id: str
    candidate_public_id: str
    resume_public_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    primary_role: Optional[str] = None
    top_skills: list[dict[str, Any]] = Field(default_factory=list)
    years_experience: Optional[float] = None
    location: Optional[str] = None
    country: Optional[str] = None
    hiring_status: Optional[str] = None
    resume_source: Optional[str] = None
    last_indexed_at: datetime


class SearchQueryParams(BaseModel):
    """Query parameters for candidate search."""

    query: Optional[str] = None
    role: Optional[str] = None
    location: Optional[str] = None
    min_experience: Optional[float] = None
    max_experience: Optional[float] = None
    org_public_id: Optional[str] = None
    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=20, ge=1, le=100)
