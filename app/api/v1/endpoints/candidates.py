"""Candidates endpoint.

Handles HTTP concerns for candidate CRUD operations.
Route prefix: /v1/candidates
"""

from fastapi import APIRouter, Depends, status
from tp360_shared.models.responses import DataResponse

from app.api.deps import get_candidate_service
from app.models.candidate import (
    CandidateResponse,
    CreateCandidateRequest,
    UpdateCandidateRequest,
)
from app.services.candidate_service import CandidateService

router = APIRouter(prefix="/candidates", tags=["candidates"])


@router.post(
    "",
    response_model=DataResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new candidate",
)
async def create_candidate(
    body: CreateCandidateRequest,
    service: CandidateService = Depends(get_candidate_service),
) -> DataResponse:
    """Create a new candidate with dedup check.

    Args:
        body: Validated candidate creation payload.
        service: Injected CandidateService.

    Returns:
        DataResponse wrapping the created candidate.
    """
    candidate = await service.create_candidate(body.model_dump())
    return DataResponse(data=CandidateResponse(**candidate).model_dump())


@router.get(
    "/{public_id}",
    response_model=DataResponse,
    summary="Get candidate by public_id",
)
async def get_candidate(
    public_id: str,
    service: CandidateService = Depends(get_candidate_service),
) -> DataResponse:
    """Get a single candidate.

    Args:
        public_id: Candidate ULID public identifier.
        service: Injected CandidateService.

    Returns:
        DataResponse wrapping the candidate.
    """
    candidate = await service.get_candidate(public_id)
    return DataResponse(data=CandidateResponse(**candidate).model_dump())


@router.patch(
    "/{public_id}",
    response_model=DataResponse,
    summary="Update candidate fields",
)
async def update_candidate(
    public_id: str,
    body: UpdateCandidateRequest,
    service: CandidateService = Depends(get_candidate_service),
) -> DataResponse:
    """Partially update candidate fields.

    Args:
        public_id: Candidate ULID public identifier.
        body: Fields to update.
        service: Injected CandidateService.

    Returns:
        DataResponse wrapping the updated candidate.
    """
    updated = await service.update_candidate(
        public_id, body.model_dump(exclude_unset=True),
    )
    return DataResponse(data=CandidateResponse(**updated).model_dump())
