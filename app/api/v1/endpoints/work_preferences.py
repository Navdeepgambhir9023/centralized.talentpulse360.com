"""Work Preferences endpoint.

Handles HTTP concerns for candidate work preference operations.
Route prefix: /v1/candidates/{candidate_id}/work-preferences
"""

from fastapi import APIRouter, Depends
from tp360_shared.models.responses import DataResponse

from app.api.deps import get_work_preferences_service
from app.models.work_preferences import (
    UpdateWorkPreferencesRequest,
    WorkPreferencesResponse,
)
from app.services.work_preferences_service import WorkPreferencesService

router = APIRouter(
    prefix="/candidates/{candidate_id}/work-preferences",
    tags=["work-preferences"],
)


@router.get(
    "",
    response_model=DataResponse,
    summary="Get work preferences",
)
async def get_preferences(
    candidate_id: str,
    service: WorkPreferencesService = Depends(get_work_preferences_service),
) -> DataResponse:
    """Get work preferences for a candidate.

    Args:
        candidate_id: Candidate ULID public identifier.
        service: Injected WorkPreferencesService.

    Returns:
        DataResponse wrapping the preferences.
    """
    preferences = await service.get_preferences(candidate_id)
    return DataResponse(
        data=WorkPreferencesResponse(**preferences).model_dump(),
    )


@router.put(
    "",
    response_model=DataResponse,
    summary="Update work preferences",
)
async def update_preferences(
    candidate_id: str,
    body: UpdateWorkPreferencesRequest,
    service: WorkPreferencesService = Depends(get_work_preferences_service),
) -> DataResponse:
    """Update or create work preferences for a candidate.

    Args:
        candidate_id: Candidate ULID public identifier.
        body: Preference fields to set.
        service: Injected WorkPreferencesService.

    Returns:
        DataResponse wrapping updated preferences.
    """
    updated = await service.update_preferences(
        candidate_id, body.model_dump(exclude_unset=True),
    )
    return DataResponse(
        data=WorkPreferencesResponse(**updated).model_dump(),
    )
