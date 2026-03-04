"""Candidate Service.

Domain: Identity
Writes to: candidates, candidate_profiles, candidate_emails
Reads from: candidates
Emits: candidate.created, candidate.profile_updated, candidate.merged
"""

import logging
from typing import Any, Optional

from tp360_shared.db.transaction import transaction
from tp360_shared.errors.exceptions import NotFoundError
from tp360_shared.events.types import EventType

from app.core.exceptions import CandidateDuplicateError
from app.events.emitter import IdentityEventEmitter
from app.repositories.candidate_email_repo import CandidateEmailRepository
from app.repositories.candidate_profile_repo import CandidateProfileRepository
from app.repositories.candidate_repo import CandidateRepository

logger = logging.getLogger(__name__)


class CandidateService:
    """Business logic for candidate creation, updates, and merging."""

    def __init__(
        self,
        candidate_repo: CandidateRepository,
        profile_repo: CandidateProfileRepository,
        email_repo: CandidateEmailRepository,
        event_emitter: IdentityEventEmitter,
    ) -> None:
        """Initialize with required repositories and event emitter.

        Args:
            candidate_repo: Candidate table access.
            profile_repo: Candidate profile table access.
            email_repo: Candidate email table access.
            event_emitter: Event emission utility.
        """
        self._candidate_repo = candidate_repo
        self._profile_repo = profile_repo
        self._email_repo = email_repo
        self._events = event_emitter

    async def create_candidate(
        self, candidate_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Create a new candidate with dedup check.

        Checks for existing candidates by email. If found, raises
        CandidateDuplicateError. On success, creates candidate record,
        initial profile, primary email, and emits candidate.created.

        Args:
            candidate_data: Validated candidate creation data.

        Returns:
            Created candidate record.

        Raises:
            CandidateDuplicateError: If email already exists.
        """
        # org_id is not a column on candidates — it's for the junction table
        org_id = candidate_data.pop("org_id", None)

        existing = await self._candidate_repo.find_by_email(
            candidate_data["email"],
        )
        if existing:
            raise CandidateDuplicateError(
                candidate_data["email"], existing["public_id"],
            )
        pool = self._candidate_repo._pool
        async with transaction(pool) as conn:
            candidate = await self._candidate_repo.create(
                candidate_data, conn=conn,
            )
            await self._create_initial_profile(candidate["id"], conn)
            await self._create_primary_email(candidate, conn)
        await self._events.emit_candidate_created(candidate)
        logger.info(
            "Candidate created",
            extra={"candidate_id": candidate["id"], "email": candidate["email"]},
        )
        return candidate

    async def get_candidate(self, public_id: str) -> dict[str, Any]:
        """Get a candidate by public_id.

        Args:
            public_id: ULID-based public identifier.

        Returns:
            Candidate record.

        Raises:
            NotFoundError: If candidate not found.
        """
        candidate = await self._candidate_repo.find_by_public_id(public_id)
        if not candidate:
            raise NotFoundError("Candidate", public_id)
        return candidate

    async def update_candidate(
        self, public_id: str, update_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Update candidate fields.

        Args:
            public_id: ULID-based public identifier.
            update_data: Fields to update.

        Returns:
            Updated candidate record.

        Raises:
            NotFoundError: If candidate not found.
        """
        candidate = await self.get_candidate(public_id)
        clean_data = {k: v for k, v in update_data.items() if v is not None}
        if not clean_data:
            return candidate
        updated = await self._candidate_repo.update(candidate["id"], clean_data)
        return updated

    async def _create_initial_profile(self, candidate_id: int, conn: Any) -> None:
        """Create empty profile for new candidate."""
        await self._profile_repo.create(
            {"candidate_id": candidate_id}, conn=conn,
        )

    async def _create_primary_email(
        self, candidate: dict[str, Any], conn: Any,
    ) -> None:
        """Create primary email record from candidate email."""
        await self._email_repo.create(
            {
                "candidate_id": candidate["id"],
                "email": candidate["email"],
                "source": candidate.get("source", "portal"),
                "is_primary": True,
            },
            conn=conn,
        )
