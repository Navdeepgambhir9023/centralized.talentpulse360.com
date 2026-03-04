"""Search Index Service.

Domain: Identity
Writes to: candidate_search_index, candidate_pool_index
Reads from: candidate_search_index, candidate_pool_index, candidates
Emits: search_index.updated
"""

import logging
from typing import Any, Optional

from tp360_shared.errors.exceptions import NotFoundError

from app.events.emitter import IdentityEventEmitter
from tp360_shared.models.pagination import OffsetPagination
from app.repositories.candidate_repo import CandidateRepository
from app.repositories.pool_index_repo import PoolIndexRepository
from app.repositories.search_index_repo import SearchIndexRepository

logger = logging.getLogger(__name__)


class SearchIndexService:
    """Business logic for candidate search and pool browsing."""

    def __init__(
        self,
        search_repo: SearchIndexRepository,
        pool_repo: PoolIndexRepository,
        candidate_repo: CandidateRepository,
        event_emitter: IdentityEventEmitter,
    ) -> None:
        """Initialize with required repositories and event emitter.

        Args:
            search_repo: Search index table access.
            pool_repo: Pool index table access.
            candidate_repo: Candidate table access.
            event_emitter: Event emission utility.
        """
        self._search_repo = search_repo
        self._pool_repo = pool_repo
        self._candidate_repo = candidate_repo
        self._events = event_emitter

    async def fulltext_search(
        self,
        query: str,
        organization_id: Optional[int] = None,
        pagination: Optional[OffsetPagination] = None,
    ) -> list[dict[str, Any]]:
        """Perform full-text search across candidate search index.

        Args:
            query: Search query string.
            organization_id: Optional org filter.
            pagination: Optional pagination params.

        Returns:
            Ranked list of search results.
        """
        return await self._search_repo.fulltext_search(
            query, organization_id, pagination,
        )

    async def browse_pool(
        self,
        organization_id: Optional[int] = None,
        target_role: Optional[str] = None,
        country_code: Optional[str] = None,
        pagination: Optional[OffsetPagination] = None,
    ) -> list[dict[str, Any]]:
        """Browse candidate pool with optional filters.

        Args:
            organization_id: Optional org filter.
            target_role: Optional role filter.
            country_code: Optional country filter.
            pagination: Optional pagination params.

        Returns:
            List of pool index records.
        """
        return await self._pool_repo.browse_pool(
            organization_id, target_role, country_code, pagination,
        )

    async def upsert_search_index(
        self, index_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Upsert a candidate search index record.

        Typically called internally after resume analysis completes.

        Args:
            index_data: Search index fields.

        Returns:
            Upserted search index record.
        """
        result = await self._search_repo.upsert_index(index_data)
        await self._events.emit_search_index_updated(
            index_data.get("candidate_id"),
        )
        logger.info(
            "Search index upserted",
            extra={"candidate_id": index_data.get("candidate_id")},
        )
        return result

    async def upsert_pool_index(
        self, index_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Upsert a candidate pool index record.

        Args:
            index_data: Pool index fields.

        Returns:
            Upserted pool index record.
        """
        result = await self._pool_repo.upsert_index(index_data)
        logger.info(
            "Pool index upserted",
            extra={"candidate_id": index_data.get("candidate_id")},
        )
        return result
