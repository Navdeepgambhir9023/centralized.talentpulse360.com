"""Repository for the candidate_pool_index table.

Domain: Identity
Writes to: candidate_pool_index
Provides pool browsing queries and index upsert operations.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)

POOL_COLUMNS = (
    "id, public_id, candidate_id, resume_id, organization_id, "
    "name, email, primary_role, primary_role_l1, primary_role_l2, "
    "primary_role_l3, all_roles, top_skills, all_skills_text, "
    "total_skills, primary_skills, years_experience, max_skill_years, "
    "location, country, city, hiring_status, resume_source, "
    "last_indexed_at, created_at, updated_at"
)


class PoolIndexRepository(BaseRepository):
    """Database access for the candidate_pool_index table."""

    table_name = "candidate_pool_index"
    entity_prefix = "cpi"

    async def browse_pool(
        self,
        organization_id: Optional[int] = None,
        role_filter: Optional[str] = None,
        country_filter: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
        conn: Optional[asyncpg.Connection] = None,
    ) -> list[dict[str, Any]]:
        """Browse the talent pool with optional filters.

        Args:
            organization_id: Optional org filter.
            role_filter: Optional primary role filter.
            country_filter: Optional country filter.
            limit: Maximum results.
            offset: Pagination offset.
            conn: Optional connection for transaction.

        Returns:
            List of pool index records.
        """
        conditions: list[str] = []
        params: list[Any] = []
        if organization_id is not None:
            params.append(organization_id)
            conditions.append(f"organization_id = ${len(params)}")
        if role_filter is not None:
            params.append(role_filter)
            conditions.append(f"primary_role = ${len(params)}")
        if country_filter is not None:
            params.append(country_filter)
            conditions.append(f"country = ${len(params)}")
        where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        params.extend([limit, offset])
        query = (
            f"SELECT {POOL_COLUMNS} FROM candidate_pool_index "
            f"{where_sql} ORDER BY last_indexed_at DESC "
            f"LIMIT ${len(params) - 1} OFFSET ${len(params)}"
        )
        acquired = await self._get_conn(conn)
        try:
            rows = await acquired.fetch(query, *params)
            return [dict(r) for r in rows]
        finally:
            await self._release_conn(acquired, conn)

    async def upsert_index(
        self, data: dict[str, Any], conn: Optional[asyncpg.Connection] = None,
    ) -> dict[str, Any]:
        """Upsert a pool index entry keyed by resume_id.

        Args:
            data: Pool index column values.
            conn: Optional connection for transaction.

        Returns:
            Upserted pool index record.
        """
        return await self.upsert(
            data=data,
            conflict_columns=["resume_id"],
            conn=conn,
        )
