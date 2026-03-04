"""Candidate Email Service.

Domain: Identity
Writes to: candidate_emails
Reads from: candidates, candidate_emails
Emits: (none — email changes are profile-level events)
"""

import logging
from typing import Any

from tp360_shared.db.transaction import transaction
from tp360_shared.errors.exceptions import NotFoundError, ValidationError

from app.repositories.candidate_email_repo import CandidateEmailRepository
from app.repositories.candidate_repo import CandidateRepository

logger = logging.getLogger(__name__)


class CandidateEmailService:
    """Business logic for candidate email management."""

    def __init__(
        self,
        candidate_repo: CandidateRepository,
        email_repo: CandidateEmailRepository,
    ) -> None:
        """Initialize with required repositories.

        Args:
            candidate_repo: Candidate table access.
            email_repo: Email table access.
        """
        self._candidate_repo = candidate_repo
        self._email_repo = email_repo

    async def list_emails(
        self, candidate_public_id: str,
    ) -> list[dict[str, Any]]:
        """List all emails for a candidate.

        Args:
            candidate_public_id: Candidate ULID public identifier.

        Returns:
            List of email records.

        Raises:
            NotFoundError: If candidate not found.
        """
        candidate = await self._resolve_candidate(candidate_public_id)
        return await self._email_repo.find_by_candidate_id(candidate["id"])

    async def add_email(
        self, candidate_public_id: str, email_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Add an email to a candidate.

        Args:
            candidate_public_id: Candidate ULID public identifier.
            email_data: Email creation data.

        Returns:
            Created email record.

        Raises:
            NotFoundError: If candidate not found.
            ValidationError: If email already exists for candidate.
        """
        candidate = await self._resolve_candidate(candidate_public_id)
        existing_emails = await self._email_repo.find_by_candidate_id(
            candidate["id"],
        )
        is_duplicate = any(
            e["email"] == email_data["email"] for e in existing_emails
        )
        if is_duplicate:
            raise ValidationError(
                f"Email '{email_data['email']}' already exists for this candidate",
            )
        email_data["candidate_id"] = candidate["id"]
        return await self._email_repo.create(email_data)

    async def set_primary(
        self, candidate_public_id: str, email_public_id: str,
    ) -> dict[str, Any]:
        """Set an email as the primary email for a candidate.

        Args:
            candidate_public_id: Candidate ULID public identifier.
            email_public_id: Email record ULID public identifier.

        Returns:
            Updated email record.

        Raises:
            NotFoundError: If candidate or email not found.
        """
        candidate = await self._resolve_candidate(candidate_public_id)
        email_record = await self._email_repo.find_by_public_id(email_public_id)
        if not email_record or email_record["candidate_id"] != candidate["id"]:
            raise NotFoundError("CandidateEmail", email_public_id)
        pool = self._candidate_repo._pool
        async with transaction(pool) as conn:
            await self._email_repo.clear_primary(candidate["id"], conn=conn)
            updated = await self._email_repo.set_primary(
                email_record["id"], conn=conn,
            )
        return updated

    async def mark_verified(
        self, candidate_public_id: str, email_public_id: str,
    ) -> dict[str, Any]:
        """Mark an email as verified.

        Args:
            candidate_public_id: Candidate ULID public identifier.
            email_public_id: Email record ULID public identifier.

        Returns:
            Updated email record.

        Raises:
            NotFoundError: If candidate or email not found.
        """
        candidate = await self._resolve_candidate(candidate_public_id)
        email_record = await self._email_repo.find_by_public_id(email_public_id)
        if not email_record or email_record["candidate_id"] != candidate["id"]:
            raise NotFoundError("CandidateEmail", email_public_id)
        return await self._email_repo.mark_verified(email_record["id"])

    async def _resolve_candidate(
        self, candidate_public_id: str,
    ) -> dict[str, Any]:
        """Look up candidate by public_id or raise NotFoundError."""
        candidate = await self._candidate_repo.find_by_public_id(
            candidate_public_id,
        )
        if not candidate:
            raise NotFoundError("Candidate", candidate_public_id)
        return candidate
