"""Search endpoint.

Handles HTTP concerns for candidate search and pool browsing.
Route prefix: /v1/search
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from tp360_shared.models.pagination import OffsetPagination
from tp360_shared.models.responses import ListResponse

from app.api.deps import get_search_index_service
from app.models.search import PoolResultItem, SearchResultItem
from app.services.search_index_service import SearchIndexService

router = APIRouter(prefix="/search", tags=["search"])


@router.get(
    "/candidates",
    response_model=ListResponse,
    summary="Full-text candidate search",
)
async def search_candidates(
    q: str = Query(..., min_length=2, max_length=500),
    organization_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(25, ge=1, le=100),
    service: SearchIndexService = Depends(get_search_index_service),
) -> ListResponse:
    """Search candidates using full-text search.

    Args:
        q: Search query string.
        organization_id: Optional org filter.
        page: Page number.
        per_page: Records per page.
        service: Injected SearchIndexService.

    Returns:
        ListResponse wrapping ranked search results.
    """
    pagination = OffsetPagination(page=page, per_page=per_page)
    results = await service.fulltext_search(q, organization_id, pagination)
    items = [SearchResultItem(**r).model_dump() for r in results]
    return ListResponse(
        data=items,
        meta={"query": q, "page": page, "per_page": per_page},
    )


@router.get(
    "/pool",
    response_model=ListResponse,
    summary="Browse candidate pool",
)
async def browse_pool(
    organization_id: Optional[int] = Query(None),
    target_role: Optional[str] = Query(None),
    country_code: Optional[str] = Query(None, max_length=3),
    page: int = Query(1, ge=1),
    per_page: int = Query(25, ge=1, le=100),
    service: SearchIndexService = Depends(get_search_index_service),
) -> ListResponse:
    """Browse the candidate pool with optional filters.

    Args:
        organization_id: Optional org filter.
        target_role: Optional role filter.
        country_code: Optional country filter.
        page: Page number.
        per_page: Records per page.
        service: Injected SearchIndexService.

    Returns:
        ListResponse wrapping pool results.
    """
    pagination = OffsetPagination(page=page, per_page=per_page)
    results = await service.browse_pool(
        organization_id, target_role, country_code, pagination,
    )
    items = [PoolResultItem(**r).model_dump() for r in results]
    return ListResponse(
        data=items,
        meta={"page": page, "per_page": per_page},
    )
