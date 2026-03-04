"""Repository for the resume_versions table.

Domain: Identity
Writes to: resume_versions
Provides CRUD for resume version history.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class ResumeVersionRepository(BaseRepository):
    """Database access for the resume_versions table."""

    table_name = "resume_versions"
    entity_prefix = "rvr"

    async def find_by_resume_id(
        self, resume_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> list[dict[str, Any]]:
        """Find all versions for a resume, ordered by version number.

        Args:
            resume_id: Internal BIGINT resume ID.
            conn: Optional connection for transaction.

        Returns:
            List of version records.
        """
        query = (
            "SELECT id, public_id, resume_id, previous_resume_id, "
            "version_number, change_reason, file_url, file_name, "
            "created_by, created_at "
            "FROM resume_versions WHERE resume_id = $1 "
            "ORDER BY version_number DESC"
        )
        acquired = await self._get_conn(conn)
        try:
            rows = await acquired.fetch(query, resume_id)
            return [dict(r) for r in rows]
        finally:
            await self._release_conn(acquired, conn)

    async def get_latest_version_number(
        self, resume_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> int:
        """Get the highest version number for a resume.

        Args:
            resume_id: Internal BIGINT resume ID.
            conn: Optional connection for transaction.

        Returns:
            Latest version number, or 0 if none exist.
        """
        query = (
            "SELECT COALESCE(MAX(version_number), 0) "
            "FROM resume_versions WHERE resume_id = $1"
        )
        acquired = await self._get_conn(conn)
        try:
            return await acquired.fetchval(query, resume_id)
        finally:
            await self._release_conn(acquired, conn)
