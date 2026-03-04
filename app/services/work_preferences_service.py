"""Work Preferences Service.

Domain: Identity
Writes to: candidate_work_preferences
Reads from: candidates, candidate_work_preferences
Emits: work_preferences.updated
"""

import logging
from typing import Any

from tp360_shared.errors.exceptions import NotFoundError

from app.events.emitter import IdentityEventEmitter
from app.repositories.candidate_repo import CandidateRepository
from app.repositories.work_preferences_repo import WorkPreferencesRepository

logger = logging.getLogger(__name__)


class WorkPreferencesService:
    """Business logic for candidate work preference management."""

    def __init__(
        self,
        candidate_repo: CandidateRepository,
        preferences_repo: WorkPreferencesRepository,
        event_emitter: IdentityEventEmitter,
    ) -> None:
        """Initialize with required repositories and event emitter.

        Args:
            candidate_repo: Candidate table access.
            preferences_repo: Work preferences table access.
            event_emitter: Event emission utility.
        """
        self._candidate_repo = candidate_repo
        self._preferences_repo = preferences_repo
        self._events = event_emitter

    async def get_preferences(
        self, candidate_public_id: str,
    ) -> dict[str, Any]:
        """Get work preferences for a candidate.

        Args:
            candidate_public_id: Candidate ULID public identifier.

        Returns:
            Work preferences record.

        Raises:
            NotFoundError: If candidate or preferences not found.
        """
        candidate = await self._resolve_candidate(candidate_public_id)
        preferences = await self._preferences_repo.find_by_candidate_id(
            candidate["id"],
        )
        if not preferences:
            raise NotFoundError("WorkPreferences", candidate_public_id)
        return preferences

    async def update_preferences(
        self,
        candidate_public_id: str,
        update_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Update or create work preferences for a candidate.

        Args:
            candidate_public_id: Candidate ULID public identifier.
            update_data: Fields to update.

        Returns:
            Updated preferences record.

        Raises:
            NotFoundError: If candidate not found.
        """
        candidate = await self._resolve_candidate(candidate_public_id)
        existing = await self._preferences_repo.find_by_candidate_id(
            candidate["id"],
        )
        clean_data = {k: v for k, v in update_data.items() if v is not None}
        if existing:
            updated = await self._preferences_repo.update(
                existing["id"], clean_data,
            )
        else:
            clean_data["candidate_id"] = candidate["id"]
            clean_data["email"] = candidate["email"]
            updated = await self._preferences_repo.create(clean_data)
        changed_fields = list(clean_data.keys())
        await self._events.emit_work_preferences_updated(
            candidate["id"], changed_fields,
        )
        logger.info(
            "Work preferences updated",
            extra={
                "candidate_id": candidate["id"],
                "changed_fields": changed_fields,
            },
        )
        return updated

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
