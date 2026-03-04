"""Deduplication Service.

Domain: Identity
Reads from: candidates, candidate_emails
Writes to: candidates (merge operations)
Emits: candidate.merged

Detects potential duplicate candidates by email, phone, or name
similarity and supports merging duplicate records.
"""

import logging
from typing import Any

from tp360_shared.db.transaction import transaction
from tp360_shared.errors.exceptions import NotFoundError

from app.core.exceptions import CandidateMergeError
from app.events.emitter import IdentityEventEmitter
from app.repositories.candidate_email_repo import CandidateEmailRepository
from app.repositories.candidate_repo import CandidateRepository

logger = logging.getLogger(__name__)


class DeduplicationService:
    """Business logic for candidate deduplication and merging."""

    def __init__(
        self,
        candidate_repo: CandidateRepository,
        email_repo: CandidateEmailRepository,
        event_emitter: IdentityEventEmitter,
    ) -> None:
        """Initialize with required repositories and event emitter.

        Args:
            candidate_repo: Candidate table access.
            email_repo: Email table access.
            event_emitter: Event emission utility.
        """
        self._candidate_repo = candidate_repo
        self._email_repo = email_repo
        self._events = event_emitter

    async def find_duplicates(
        self, email: str,
    ) -> list[dict[str, Any]]:
        """Find potential duplicate candidates by email.

        Args:
            email: Email address to check.

        Returns:
            List of candidate records with matching email.
        """
        candidate = await self._candidate_repo.find_by_email(email)
        if not candidate:
            return []
        return [candidate]

    async def merge_candidates(
        self, primary_public_id: str, duplicate_public_id: str,
    ) -> dict[str, Any]:
        """Merge a duplicate candidate into the primary record.

        Transfers emails from the duplicate to the primary candidate,
        then soft-deletes the duplicate. This is an irreversible
        operation.

        Args:
            primary_public_id: ULID of the primary (surviving) candidate.
            duplicate_public_id: ULID of the duplicate to merge.

        Returns:
            Updated primary candidate record.

        Raises:
            NotFoundError: If either candidate not found.
            CandidateMergeError: If merge is not allowed.
        """
        primary = await self._resolve_candidate(primary_public_id)
        duplicate = await self._resolve_candidate(duplicate_public_id)
        if primary["id"] == duplicate["id"]:
            raise CandidateMergeError("Cannot merge a candidate with itself")
        if not duplicate.get("is_active", True):
            raise CandidateMergeError(
                "Duplicate candidate is already inactive",
            )
        pool = self._candidate_repo._pool
        async with transaction(pool) as conn:
            await self._transfer_emails(
                primary["id"], duplicate["id"], conn,
            )
            await self._candidate_repo.update(
                duplicate["id"],
                {
                    "is_active": False,
                    "merged_into_id": primary["id"],
                },
                conn=conn,
            )
        await self._events.emit_candidate_merged(
            primary["id"], duplicate["id"],
        )
        logger.info(
            "Candidates merged",
            extra={
                "primary_id": primary["id"],
                "duplicate_id": duplicate["id"],
            },
        )
        return await self._candidate_repo.find_by_id(primary["id"])

    async def _transfer_emails(
        self, primary_id: int, duplicate_id: int, conn: Any,
    ) -> None:
        """Move emails from duplicate candidate to primary."""
        dup_emails = await self._email_repo.find_by_candidate_id(duplicate_id)
        for email_record in dup_emails:
            await self._email_repo.update(
                email_record["id"],
                {"candidate_id": primary_id, "is_primary": False},
                conn=conn,
            )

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
