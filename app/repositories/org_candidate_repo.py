"""Repository for the organization_candidates table.

Domain: Identity
Writes to: organization_candidates
Provides CRUD for candidate-organization linking.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository
from tp360_shared.models.pagination import OffsetPagination, PaginatedResult

logger = logging.getLogger(__name__)


class OrgCandidateRepository(BaseRepository):
    """Database access for the organization_candidates table."""

    table_name = "organization_candidates"
    entity_prefix = "ocn"

    async def find_by_org_and_candidate(
        self,
        organization_id: int,
        candidate_id: int,
        conn: Optional[asyncpg.Connection] = None,
    ) -> Optional[dict[str, Any]]:
        """Find a specific org-candidate link.

        Args:
            organization_id: Internal BIGINT org ID.
            candidate_id: Internal BIGINT candidate ID.
            conn: Optional connection for transaction.

        Returns:
            Link record or None.
        """
        query = (
            "SELECT id, public_id, organization_id, candidate_id, "
            "source, added_by, notes, tags, is_active, "
            "created_at, updated_at "
            "FROM organization_candidates "
            "WHERE organization_id = $1 AND candidate_id = $2"
        )
        acquired = await self._get_conn(conn)
        try:
            row = await acquired.fetchrow(query, organization_id, candidate_id)
            return dict(row) if row else None
        finally:
            await self._release_conn(acquired, conn)

    async def find_by_organization(
        self,
        organization_id: int,
        pagination: Optional[OffsetPagination] = None,
        conn: Optional[asyncpg.Connection] = None,
    ) -> PaginatedResult:
        """Find all candidates linked to an organization.

        Args:
            organization_id: Internal BIGINT org ID.
            pagination: Offset pagination parameters.
            conn: Optional connection for transaction.

        Returns:
            Paginated list of org-candidate link records.
        """
        return await self.find_many(
            filters={"organization_id": organization_id, "is_active": True},
            pagination=pagination,
            conn=conn,
        )
