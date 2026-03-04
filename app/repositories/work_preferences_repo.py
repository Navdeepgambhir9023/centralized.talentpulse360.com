"""Repository for the candidate_work_preferences table.

Domain: Identity
Writes to: candidate_work_preferences
Provides CRUD for structured work preference data.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class WorkPreferencesRepository(BaseRepository):
    """Database access for the candidate_work_preferences table."""

    table_name = "candidate_work_preferences"
    entity_prefix = "cwp"

    async def find_by_candidate_id(
        self, candidate_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> Optional[dict[str, Any]]:
        """Find active work preferences for a candidate.

        Args:
            candidate_id: Internal BIGINT candidate ID.
            conn: Optional connection for transaction.

        Returns:
            Work preferences record or None.
        """
        query = (
            "SELECT id, public_id, candidate_id, email, "
            "willing_to_relocate, work_location_preferences, "
            "employment_types, work_arrangement, work_timing, "
            "work_permit_status, work_authorization_countries, "
            "start_date, notice_period_days, available_immediately, "
            "compensation, current_location, open_to_travel, "
            "max_travel_percentage, resume_id, is_active, "
            "metadata, created_at, updated_at "
            "FROM candidate_work_preferences "
            "WHERE candidate_id = $1 AND is_active = true "
            "ORDER BY created_at DESC LIMIT 1"
        )
        acquired = await self._get_conn(conn)
        try:
            row = await acquired.fetchrow(query, candidate_id)
            return dict(row) if row else None
        finally:
            await self._release_conn(acquired, conn)
