"""Pydantic schemas for candidate email operations.

Defines request and response models for the /candidates/{id}/emails endpoints.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class AddEmailRequest(BaseModel):
    """Request body for adding an email to a candidate."""

    email: EmailStr
    source: Optional[str] = None
    is_primary: bool = False


class CandidateEmailResponse(BaseModel):
    """Email record returned in API responses."""

    public_id: str
    email: str
    source: Optional[str] = None
    is_primary: bool = False
    is_verified: bool = False
    verified_at: Optional[datetime] = None
    created_at: datetime
