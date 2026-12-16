"""Resume Versions endpoint.

Handles HTTP concerns for resume version listing.
Route prefix: /v1/resumes/{resume_id}/versions
"""

from fastapi import APIRouter, Depends
from tp360_shared.models.responses import ListResponse

from app.api.deps import get_resume_service
from app.models.resume import ResumeVersionResponse
from app.services.resume_service import ResumeService

router = APIRouter(
    prefix="/resumes/{resume_id}/versions",
    tags=["resume-versions"],
)


@router.get(
    "",
    response_model=ListResponse,
    summary="List resume versions",
)
async def list_versions(
    resume_id: str,
    service: ResumeService = Depends(get_resume_service),
) -> ListResponse:
    """List all versions for a resume.

    Args:
        resume_id: Resume ULID public identifier.
        service: Injected ResumeService.

    Returns:
        ListResponse wrapping version records.
    """
    versions = await service.list_versions(resume_id)
    items = [
        ResumeVersionResponse(
            **{**v, "resume_public_id": resume_id},
        ).model_dump()
        for v in versions
    ]
    return ListResponse(data=items, meta={"total": len(items)})
