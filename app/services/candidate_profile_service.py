"""Candidate Profile Service.

Domain: Identity
Writes to: candidate_profiles
Reads from: candidates, candidate_profiles
Emits: candidate.profile_updated
"""

import logging
from typing import Any

from tp360_shared.errors.exceptions import NotFoundError

from app.events.emitter import IdentityEventEmitter
from app.repositories.candidate_profile_repo import CandidateProfileRepository
from app.repositories.candidate_repo import CandidateRepository

logger = logging.getLogger(__name__)


class CandidateProfileService:
    """Business logic for candidate profile management."""

    def __init__(
        self,
        candidate_repo: CandidateRepository,
        profile_repo: CandidateProfileRepository,
        event_emitter: IdentityEventEmitter,
    ) -> None:
        """Initialize with repositories and event emitter.

        Args:
            candidate_repo: Candidate table access.
            profile_repo: Profile table access.
            event_emitter: Event emission utility.
        """
        self._candidate_repo = candidate_repo
        self._profile_repo = profile_repo
        self._events = event_emitter

    async def get_profile(self, candidate_public_id: str) -> dict[str, Any]:
        """Get candidate profile by candidate public_id.

        Args:
            candidate_public_id: Candidate ULID public identifier.

        Returns:
            Profile record.

        Raises:
            NotFoundError: If candidate or profile not found.
        """
        candidate = await self._candidate_repo.find_by_public_id(
            candidate_public_id,
        )
        if not candidate:
            raise NotFoundError("Candidate", candidate_public_id)
        profile = await self._profile_repo.find_by_candidate_id(candidate["id"])
        if not profile:
            raise NotFoundError("CandidateProfile", candidate_public_id)
        return profile

    async def update_profile(
        self, candidate_public_id: str, update_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Update candidate profile fields.

        Args:
            candidate_public_id: Candidate ULID public identifier.
            update_data: Fields to update.

        Returns:
            Updated profile record.

        Raises:
            NotFoundError: If candidate or profile not found.
        """
        candidate = await self._candidate_repo.find_by_public_id(
            candidate_public_id,
        )
        if not candidate:
            raise NotFoundError("Candidate", candidate_public_id)
        profile = await self._profile_repo.find_by_candidate_id(candidate["id"])
        if not profile:
            raise NotFoundError("CandidateProfile", candidate_public_id)
        clean_data = {k: v for k, v in update_data.items() if v is not None}
        if not clean_data:
            return profile
        updated = await self._profile_repo.update(profile["id"], clean_data)
        changed_fields = list(clean_data.keys())
        await self._events.emit_profile_updated(
            candidate["id"], changed_fields,
        )
        logger.info(
            "Profile updated",
            extra={
                "candidate_id": candidate["id"],
                "changed_fields": changed_fields,
            },
        )
        return updated
