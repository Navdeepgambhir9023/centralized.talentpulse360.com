"""Repository for the candidate_search_index table.

Domain: Identity
Writes to: candidate_search_index
Provides search queries and index upsert operations for ATS.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)

SEARCH_COLUMNS = (
    "id, public_id, candidate_id, resume_id, organization_id, "
    "name, email, phone, primary_role, roles, skills, "
    "experience_years, current_location, headline, "
    "last_indexed_at, created_at, updated_at"
)


class SearchIndexRepository(BaseRepository):
    """Database access for the candidate_search_index table."""

    table_name = "candidate_search_index"
    entity_prefix = "csi"

    async def fulltext_search(
        self,
        query_text: str,
        organization_id: Optional[int] = None,
        limit: int = 20,
        offset: int = 0,
        conn: Optional[asyncpg.Connection] = None,
    ) -> list[dict[str, Any]]:
        """Perform full-text search on the candidate search index.

        Args:
            query_text: Search query string.
            organization_id: Optional org filter.
            limit: Maximum results.
            offset: Pagination offset.
            conn: Optional connection for transaction.

        Returns:
            List of matching search index records.
        """
        conditions = ["fulltext_vector @@ plainto_tsquery('english', $1)"]
        params: list[Any] = [query_text]
        if organization_id is not None:
            conditions.append(f"organization_id = ${len(params) + 1}")
            params.append(organization_id)
        where_sql = " AND ".join(conditions)
        params.extend([limit, offset])
        query = (
            f"SELECT {SEARCH_COLUMNS} FROM candidate_search_index "
            f"WHERE {where_sql} "
            f"ORDER BY ts_rank(fulltext_vector, plainto_tsquery('english', $1)) DESC "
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
        """Upsert a search index entry keyed by resume_id.

        Args:
            data: Search index column values.
            conn: Optional connection for transaction.

        Returns:
            Upserted search index record.
        """
        return await self.upsert(
            data=data,
            conflict_columns=["resume_id"],
            conn=conn,
        )
