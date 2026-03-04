"""Internal endpoint.

Service-to-service endpoints not exposed to public API.
Route prefix: /internal
"""

from fastapi import APIRouter, Depends
from tp360_shared.models.responses import DataResponse

from app.api.deps import get_candidate_service, get_resume_service
from app.models.candidate import CandidateResponse
from app.models.resume import ResumeResponse
from app.services.candidate_service import CandidateService
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/internal", tags=["internal"])


@router.get(
    "/candidates/by-email/{email}",
    response_model=DataResponse,
    summary="Resolve candidate by email (internal)",
)
async def resolve_by_email(
    email: str,
    service: CandidateService = Depends(get_candidate_service),
) -> DataResponse:
    """Look up a candidate by email for cross-service resolution.

    Args:
        email: Candidate email address.
        service: Injected CandidateService.

    Returns:
        DataResponse wrapping the candidate record.
    """
    candidate = await service._candidate_repo.find_by_email(email)
    if not candidate:
        return DataResponse(data=None)
    return DataResponse(
        data=CandidateResponse(**candidate).model_dump(),
    )


@router.get(
    "/candidates/{public_id}",
    response_model=DataResponse,
    summary="Get candidate (internal)",
)
async def get_candidate_internal(
    public_id: str,
    service: CandidateService = Depends(get_candidate_service),
) -> DataResponse:
    """Get candidate for cross-service reads.

    Args:
        public_id: Candidate ULID public identifier.
        service: Injected CandidateService.

    Returns:
        DataResponse wrapping the candidate.
    """
    candidate = await service.get_candidate(public_id)
    return DataResponse(
        data=CandidateResponse(**candidate).model_dump(),
    )


@router.get(
    "/resumes/{public_id}",
    response_model=DataResponse,
    summary="Get resume (internal)",
)
async def get_resume_internal(
    public_id: str,
    service: ResumeService = Depends(get_resume_service),
) -> DataResponse:
    """Get resume for cross-service reads.

    Args:
        public_id: Resume ULID public identifier.
        service: Injected ResumeService.

    Returns:
        DataResponse wrapping the resume.
    """
    resume = await service.get_resume(public_id)
    return DataResponse(data=ResumeResponse(**resume).model_dump())
