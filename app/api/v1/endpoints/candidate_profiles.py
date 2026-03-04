"""Candidate Profiles endpoint.

Handles HTTP concerns for candidate profile operations.
Route prefix: /v1/candidates/{candidate_id}/profile
"""

from fastapi import APIRouter, Depends
from tp360_shared.models.responses import DataResponse

from app.api.deps import get_candidate_profile_service
from app.models.candidate_profile import (
    CandidateProfileResponse,
    UpdateProfileRequest,
)
from app.services.candidate_profile_service import CandidateProfileService

router = APIRouter(
    prefix="/candidates/{candidate_id}/profile",
    tags=["candidate-profiles"],
)


@router.get(
    "",
    response_model=DataResponse,
    summary="Get candidate profile",
)
async def get_profile(
    candidate_id: str,
    service: CandidateProfileService = Depends(get_candidate_profile_service),
) -> DataResponse:
    """Get the profile for a candidate.

    Args:
        candidate_id: Candidate ULID public identifier.
        service: Injected CandidateProfileService.

    Returns:
        DataResponse wrapping the profile.
    """
    profile = await service.get_profile(candidate_id)
    return DataResponse(
        data=CandidateProfileResponse(**profile).model_dump(),
    )


@router.patch(
    "",
    response_model=DataResponse,
    summary="Update candidate profile",
)
async def update_profile(
    candidate_id: str,
    body: UpdateProfileRequest,
    service: CandidateProfileService = Depends(get_candidate_profile_service),
) -> DataResponse:
    """Update profile fields for a candidate.

    Args:
        candidate_id: Candidate ULID public identifier.
        body: Fields to update.
        service: Injected CandidateProfileService.

    Returns:
        DataResponse wrapping the updated profile.
    """
    updated = await service.update_profile(
        candidate_id, body.model_dump(exclude_unset=True),
    )
    return DataResponse(
        data=CandidateProfileResponse(**updated).model_dump(),
    )
