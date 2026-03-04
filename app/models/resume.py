"""Pydantic schemas for resume operations.

Defines request and response models for resume upload, status, and versions.
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class ResumeUploadMeta(BaseModel):
    """Metadata for resume upload request."""

    candidate_public_id: str
    source: str = Field(
        ..., description="Upload source: 'candidate' or 'recruiter'",
    )
    job_public_id: Optional[str] = None
    org_public_id: Optional[str] = None


class ResumeResponse(BaseModel):
    """Resume data returned in API responses."""

    public_id: str
    candidate_id: Optional[int] = None
    candidate_public_id: Optional[str] = None
    job_id: Optional[int] = None
    job_public_id: Optional[str] = None
    organization_id: Optional[int] = None
    org_public_id: Optional[str] = None
    original_file_name: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    hiring_status: str = "new"
    analysis_status: str = "pending"
    pii_masked: bool = False
    resume_source: Optional[str] = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime


class ResumeVersionResponse(BaseModel):
    """Resume version data returned in API responses."""

    public_id: str
    resume_public_id: str
    version_number: int
    change_reason: Optional[str] = None
    file_url: Optional[str] = None
    file_name: Optional[str] = None
    created_at: datetime


class ResumeStatusResponse(BaseModel):
    """Resume analysis status response."""

    public_id: str
    analysis_status: str
    queue_position: Optional[int] = None


class UpdateResumeStatusRequest(BaseModel):
    """Request body for updating resume analysis status (internal API)."""

    analysis_status: str = Field(
        ..., description="New status: pending, queued, analyzing, analyzed, failed",
    )
    queue_position: Optional[int] = None
