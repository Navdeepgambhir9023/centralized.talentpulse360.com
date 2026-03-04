"""Repository for the candidate_emails table.

Domain: Identity
Writes to: candidate_emails
Provides CRUD for candidate email records.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class CandidateEmailRepository(BaseRepository):
    """Database access for the candidate_emails table."""

    table_name = "candidate_emails"
    entity_prefix = "cem"

    async def find_by_candidate_id(
        self, candidate_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> list[dict[str, Any]]:
        """Find all emails for a candidate.

        Args:
            candidate_id: Internal BIGINT candidate ID.
            conn: Optional connection for transaction.

        Returns:
            List of email records.
        """
        query = (
            "SELECT id, public_id, candidate_id, email, source, "
            "is_primary, is_verified, verified_at, created_at "
            "FROM candidate_emails WHERE candidate_id = $1 "
            "ORDER BY is_primary DESC, created_at ASC"
        )
        acquired = await self._get_conn(conn)
        try:
            rows = await acquired.fetch(query, candidate_id)
            return [dict(r) for r in rows]
        finally:
            await self._release_conn(acquired, conn)

    async def clear_primary(
        self, candidate_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> None:
        """Clear the is_primary flag for all emails of a candidate.

        Args:
            candidate_id: Internal BIGINT candidate ID.
            conn: Optional connection for transaction.
        """
        query = (
            "UPDATE candidate_emails SET is_primary = false "
            "WHERE candidate_id = $1 AND is_primary = true"
        )
        acquired = await self._get_conn(conn)
        try:
            await acquired.execute(query, candidate_id)
        finally:
            await self._release_conn(acquired, conn)

    async def set_primary(
        self, email_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> Optional[dict[str, Any]]:
        """Set a specific email as primary.

        Args:
            email_id: Internal BIGINT email record ID.
            conn: Optional connection for transaction.

        Returns:
            Updated email record or None.
        """
        query = (
            "UPDATE candidate_emails SET is_primary = true "
            "WHERE id = $1 RETURNING *"
        )
        acquired = await self._get_conn(conn)
        try:
            row = await acquired.fetchrow(query, email_id)
            return dict(row) if row else None
        finally:
            await self._release_conn(acquired, conn)

    async def mark_verified(
        self, email_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> Optional[dict[str, Any]]:
        """Mark an email as verified.

        Args:
            email_id: Internal BIGINT email record ID.
            conn: Optional connection for transaction.

        Returns:
            Updated email record or None.
        """
        query = (
            "UPDATE candidate_emails SET is_verified = true, "
            "verified_at = now() WHERE id = $1 RETURNING *"
        )
        acquired = await self._get_conn(conn)
        try:
            row = await acquired.fetchrow(query, email_id)
            return dict(row) if row else None
        finally:
            await self._release_conn(acquired, conn)
