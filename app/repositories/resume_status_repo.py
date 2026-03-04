"""Repository for the resume_status_history table.

Domain: Identity
Writes to: resume_status_history
Provides audit trail creation for resume status transitions.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class ResumeStatusRepository(BaseRepository):
    """Database access for the resume_status_history table."""

    table_name = "resume_status_history"
    entity_prefix = "rsh"

    async def find_by_resume_id(
        self, resume_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> list[dict[str, Any]]:
        """Find all status history entries for a resume.

        Args:
            resume_id: Internal BIGINT resume ID.
            conn: Optional connection for transaction.

        Returns:
            List of status history records ordered by creation date.
        """
        query = (
            "SELECT id, public_id, resume_id, previous_status, "
            "new_status, changed_by, change_reason, metadata, created_at "
            "FROM resume_status_history WHERE resume_id = $1 "
            "ORDER BY created_at DESC"
        )
        acquired = await self._get_conn(conn)
        try:
            rows = await acquired.fetch(query, resume_id)
            return [dict(r) for r in rows]
        finally:
            await self._release_conn(acquired, conn)
