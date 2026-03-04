"""Repository for the candidate_profiles table.

Domain: Identity
Writes to: candidate_profiles
Provides CRUD for extended candidate profile data.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class CandidateProfileRepository(BaseRepository):
    """Database access for the candidate_profiles table."""

    table_name = "candidate_profiles"
    entity_prefix = "cpf"

    async def find_by_candidate_id(
        self, candidate_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> Optional[dict[str, Any]]:
        """Find profile by candidate internal ID.

        Args:
            candidate_id: Internal BIGINT candidate ID.
            conn: Optional connection for transaction.

        Returns:
            Profile record or None.
        """
        query = (
            "SELECT id, public_id, candidate_id, headline, summary, "
            "education, experience_summary, certifications, languages, "
            "portfolio_urls, profile_completeness, metadata, "
            "created_at, updated_at "
            "FROM candidate_profiles WHERE candidate_id = $1"
        )
        acquired = await self._get_conn(conn)
        try:
            row = await acquired.fetchrow(query, candidate_id)
            return dict(row) if row else None
        finally:
            await self._release_conn(acquired, conn)
