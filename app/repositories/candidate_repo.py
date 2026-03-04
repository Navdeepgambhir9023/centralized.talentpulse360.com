"""Repository for the candidates table.

Domain: Identity
Writes to: candidates
Provides CRUD and lookup operations for candidate records.
"""

import logging
from typing import Any, Optional

import asyncpg

from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class CandidateRepository(BaseRepository):
    """Database access for the candidates table."""

    table_name = "candidates"
    entity_prefix = "cnd"

    async def find_by_email(
        self, email: str, conn: Optional[asyncpg.Connection] = None,
    ) -> Optional[dict[str, Any]]:
        """Find a candidate by email address.

        Args:
            email: Email address to search.
            conn: Optional connection for transaction.

        Returns:
            Candidate record or None.
        """
        query = (
            "SELECT id, public_id, auth_user_id, name, email, "
            "phone_numbers, timezone, country, city, state, "
            "linkedin_url, do_not_call, onboarding_completed, "
            "onboarding_step, total_applications, is_active, "
            "source, metadata, created_at, updated_at "
            "FROM candidates WHERE email = $1 AND is_active = true"
        )
        acquired = await self._get_conn(conn)
        try:
            row = await acquired.fetchrow(query, email)
            return dict(row) if row else None
        finally:
            await self._release_conn(acquired, conn)

    async def find_by_auth_user_id(
        self, auth_user_id: str, conn: Optional[asyncpg.Connection] = None,
    ) -> Optional[dict[str, Any]]:
        """Find a candidate by Supabase auth UUID.

        Args:
            auth_user_id: Supabase auth user UUID.
            conn: Optional connection for transaction.

        Returns:
            Candidate record or None.
        """
        query = (
            "SELECT id, public_id, auth_user_id, name, email, "
            "phone_numbers, timezone, country, city, state, "
            "linkedin_url, do_not_call, onboarding_completed, "
            "onboarding_step, total_applications, is_active, "
            "source, metadata, created_at, updated_at "
            "FROM candidates WHERE auth_user_id = $1"
        )
        acquired = await self._get_conn(conn)
        try:
            row = await acquired.fetchrow(query, auth_user_id)
            return dict(row) if row else None
        finally:
            await self._release_conn(acquired, conn)

    async def increment_total_applications(
        self, candidate_id: int, conn: Optional[asyncpg.Connection] = None,
    ) -> None:
        """Increment total_applications counter by 1.

        Args:
            candidate_id: Internal BIGINT id.
            conn: Optional connection for transaction.
        """
        query = (
            "UPDATE candidates SET total_applications = total_applications + 1 "
            "WHERE id = $1"
        )
        acquired = await self._get_conn(conn)
        try:
            await acquired.execute(query, candidate_id)
        finally:
            await self._release_conn(acquired, conn)
