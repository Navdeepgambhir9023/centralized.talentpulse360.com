"""Resumes endpoint.

Handles HTTP concerns for resume CRUD and status operations.
Route prefix: /v1/resumes
"""

from fastapi import APIRouter, Depends, status
from tp360_shared.models.responses import DataResponse

from app.api.deps import get_resume_service
from app.models.resume import (
    ResumeResponse,
    ResumeUploadMeta,
    UpdateResumeStatusRequest,
)
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post(
    "",
    response_model=DataResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a resume record",
)
async def create_resume(
    body: ResumeUploadMeta,
    service: ResumeService = Depends(get_resume_service),
) -> DataResponse:
    """Create a new resume record with initial version.

    Args:
        body: Resume upload metadata.
        service: Injected ResumeService.

    Returns:
        DataResponse wrapping the created resume.
    """
    resume = await service.create_resume(body.model_dump())
    return DataResponse(data=ResumeResponse(**resume).model_dump())


@router.get(
    "/{public_id}",
    response_model=DataResponse,
    summary="Get resume by public_id",
)
async def get_resume(
    public_id: str,
    service: ResumeService = Depends(get_resume_service),
) -> DataResponse:
    """Get a single resume record.

    Args:
        public_id: Resume ULID public identifier.
        service: Injected ResumeService.

    Returns:
        DataResponse wrapping the resume.
    """
    resume = await service.get_resume(public_id)
    return DataResponse(data=ResumeResponse(**resume).model_dump())
