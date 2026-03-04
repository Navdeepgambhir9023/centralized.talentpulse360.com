"""Identity Event Emitter.

Domain-specific wrapper around tp360_shared.events.emitter.EventEmitter.
Provides typed helper methods for every event the identity-service emits.
"""

import logging
from typing import Any, Optional

from tp360_shared.events.emitter import EventEmitter

from app.events import types

logger = logging.getLogger(__name__)


class IdentityEventEmitter:
    """Wraps shared EventEmitter with identity domain helpers."""

    def __init__(self, event_emitter: EventEmitter) -> None:
        """Initialize with shared event emitter.

        Args:
            event_emitter: Shared EventEmitter instance.
        """
        self._emitter = event_emitter

    async def emit_candidate_created(
        self, candidate: dict[str, Any],
    ) -> None:
        """Emit candidate.created event.

        Args:
            candidate: Created candidate record.
        """
        await self._emitter.emit(
            event_type=types.CANDIDATE_CREATED,
            aggregate_id=candidate["id"],
            aggregate_type="candidate",
            payload={
                "public_id": candidate["public_id"],
                "email": candidate["email"],
                "full_name": candidate.get("full_name"),
                "source": candidate.get("source"),
            },
        )

    async def emit_profile_updated(
        self,
        candidate_id: int,
        changed_fields: list[str],
    ) -> None:
        """Emit candidate.profile_updated event.

        Args:
            candidate_id: Internal candidate BIGINT id.
            changed_fields: List of field names that changed.
        """
        await self._emitter.emit(
            event_type=types.CANDIDATE_PROFILE_UPDATED,
            aggregate_id=candidate_id,
            aggregate_type="candidate",
            payload={"changed_fields": changed_fields},
        )

    async def emit_candidate_merged(
        self, primary_id: int, duplicate_id: int,
    ) -> None:
        """Emit candidate.merged event.

        Args:
            primary_id: Surviving candidate internal id.
            duplicate_id: Merged-away candidate internal id.
        """
        await self._emitter.emit(
            event_type=types.CANDIDATE_MERGED,
            aggregate_id=primary_id,
            aggregate_type="candidate",
            payload={
                "primary_id": primary_id,
                "duplicate_id": duplicate_id,
            },
        )

    async def emit_candidate_linked_to_org(
        self, candidate_id: int, organization_id: int,
    ) -> None:
        """Emit candidate.linked_to_org event.

        Args:
            candidate_id: Internal candidate BIGINT id.
            organization_id: Internal org BIGINT id.
        """
        await self._emitter.emit(
            event_type=types.CANDIDATE_LINKED_TO_ORG,
            aggregate_id=candidate_id,
            aggregate_type="candidate",
            payload={"organization_id": organization_id},
        )

    async def emit_resume_stored(
        self,
        resume: dict[str, Any],
        candidate: dict[str, Any],
    ) -> None:
        """Emit resume.stored event.

        Args:
            resume: Created resume record.
            candidate: Owning candidate record.
        """
        await self._emitter.emit(
            event_type=types.RESUME_STORED,
            aggregate_id=resume["id"],
            aggregate_type="resume",
            payload={
                "resume_public_id": resume["public_id"],
                "candidate_id": candidate["id"],
                "file_url": resume.get("original_file_url"),
            },
        )

    async def emit_work_preferences_updated(
        self,
        candidate_id: int,
        changed_fields: list[str],
    ) -> None:
        """Emit work_preferences.updated event.

        Args:
            candidate_id: Internal candidate BIGINT id.
            changed_fields: List of field names that changed.
        """
        await self._emitter.emit(
            event_type=types.WORK_PREFERENCES_UPDATED,
            aggregate_id=candidate_id,
            aggregate_type="candidate",
            payload={"changed_fields": changed_fields},
        )

    async def emit_search_index_updated(
        self, candidate_id: Optional[int],
    ) -> None:
        """Emit search_index.updated event.

        Args:
            candidate_id: Internal candidate BIGINT id.
        """
        if candidate_id is None:
            return
        await self._emitter.emit(
            event_type=types.SEARCH_INDEX_UPDATED,
            aggregate_id=candidate_id,
            aggregate_type="candidate",
            payload={},
        )
