"""Repository for the resumes table.

Domain: Identity
Writes to: resumes
Provides CRUD and status management for resume records.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)

RESUME_COLUMNS = (
    "id, public_id, candidate_id, job_id, organization_id, "
    "original_file_url, original_file_name, file_type, file_size, "
    "applicant_name, email, hiring_status, pii_masked, "
    "masked_resume_link, analysis_status, queue_position, "
    "raw_resume_text, resume_source, is_active, metadata, "
    "created_at, updated_at"
)


class ResumeRepository(BaseRepository):
    """Database access for the resumes table."""

    table_name = "resumes"
    entity_prefix = "res"

    async def find_by_candidate_id(
        self, candidate_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> list[dict[str, Any]]:
        """Find all resumes for a candidate.

        Args:
            candidate_id: Internal BIGINT candidate ID.
            conn: Optional connection for transaction.

        Returns:
            List of resume records ordered by creation date.
        """
        query = (
            f"SELECT {RESUME_COLUMNS} FROM resumes "
            "WHERE candidate_id = $1 AND is_active = true "
            "ORDER BY created_at DESC"
        )
        acquired = await self._get_conn(conn)
        try:
            rows = await acquired.fetch(query, candidate_id)
            return [dict(r) for r in rows]
        finally:
            await self._release_conn(acquired, conn)

    async def update_analysis_status(
        self,
        resume_id: int,
        analysis_status: str,
        queue_position: Optional[int] = None,
        conn: Optional[asyncpg.Connection] = None,
    ) -> Optional[dict[str, Any]]:
        """Update the analysis status of a resume.

        Args:
            resume_id: Internal BIGINT resume ID.
            analysis_status: New analysis status string.
            queue_position: Optional queue position.
            conn: Optional connection for transaction.

        Returns:
            Updated resume record or None.
        """
        query = (
            "UPDATE resumes SET analysis_status = $1, queue_position = $2 "
            "WHERE id = $3 RETURNING *"
        )
        acquired = await self._get_conn(conn)
        try:
            row = await acquired.fetchrow(
                query, analysis_status, queue_position, resume_id,
            )
            return dict(row) if row else None
        finally:
            await self._release_conn(acquired, conn)
