"""Organization Candidates endpoint.

Handles HTTP concerns for linking candidates to organizations.
Route prefix: /v1/organizations/{org_id}/candidates
"""

from fastapi import APIRouter, Depends, Query, status
from tp360_shared.models.pagination import OffsetPagination
from tp360_shared.models.responses import DataResponse, ListResponse

from app.api.deps import get_org_candidate_service
from app.models.common import LinkCandidateRequest, OrgCandidateResponse
from app.services.org_candidate_service import OrgCandidateService

router = APIRouter(
    prefix="/organizations/{org_id}/candidates",
    tags=["organization-candidates"],
)


@router.post(
    "",
    response_model=DataResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Link candidate to organization",
)
async def link_candidate(
    org_id: int,
    body: LinkCandidateRequest,
    service: OrgCandidateService = Depends(get_org_candidate_service),
) -> DataResponse:
    """Link a candidate to an organization.

    Args:
        org_id: Organization internal ID.
        body: Link payload with candidate_public_id and source.
        service: Injected OrgCandidateService.

    Returns:
        DataResponse wrapping the created link record.
    """
    link = await service.link_candidate(
        org_id, body.candidate_public_id, body.source,
    )
    return DataResponse(
        data=OrgCandidateResponse(**link).model_dump(),
    )


@router.get(
    "",
    response_model=ListResponse,
    summary="List candidates in organization",
)
async def list_org_candidates(
    org_id: int,
    page: int = Query(1, ge=1),
    per_page: int = Query(25, ge=1, le=100),
    service: OrgCandidateService = Depends(get_org_candidate_service),
) -> ListResponse:
    """List candidates linked to an organization.

    Args:
        org_id: Organization internal ID.
        page: Page number (1-indexed).
        per_page: Records per page.
        service: Injected OrgCandidateService.

    Returns:
        ListResponse wrapping link records.
    """
    pagination = OffsetPagination(page=page, per_page=per_page)
    records = await service.list_by_organization(org_id, pagination)
    items = [OrgCandidateResponse(**r).model_dump() for r in records]
    return ListResponse(
        data=items,
        meta={"page": page, "per_page": per_page, "total": len(items)},
    )
