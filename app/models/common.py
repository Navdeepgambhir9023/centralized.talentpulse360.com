"""Shared response models for the identity service.

Common response wrappers and status models used across endpoints.
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class OrgCandidateResponse(BaseModel):
    """Organization-candidate link data returned in API responses."""

    public_id: str
    org_public_id: str
    candidate_public_id: str
    source: Optional[str] = None
    notes: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    is_active: bool = True
    created_at: datetime
    updated_at: datetime


class LinkCandidateRequest(BaseModel):
    """Request body for linking a candidate to an organization."""

    candidate_public_id: str
    source: Optional[str] = None
    notes: Optional[str] = None
    tags: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str
    service: str
    version: str = "1.0.0"
    checks: dict[str, str] = Field(default_factory=dict)
    uptime_seconds: float = 0.0
    is_database_connected: bool = False
