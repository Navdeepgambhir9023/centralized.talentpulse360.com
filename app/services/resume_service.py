"""Resume Service.

Domain: Identity
Writes to: resumes, resume_versions, resume_status_history
Reads from: candidates, resumes
Emits: resume.stored, resume.version_created
"""

import logging
from typing import Any, Optional

from tp360_shared.db.transaction import transaction
from tp360_shared.errors.exceptions import NotFoundError
from tp360_shared.events.types import EventType

from app.core.exceptions import InvalidStatusTransitionError
from app.events.emitter import IdentityEventEmitter
from app.repositories.candidate_repo import CandidateRepository
from app.repositories.resume_repo import ResumeRepository
from app.repositories.resume_status_repo import ResumeStatusRepository
from app.repositories.resume_version_repo import ResumeVersionRepository

logger = logging.getLogger(__name__)

VALID_STATUS_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"queued", "analyzing", "failed"},
    "queued": {"analyzing", "failed"},
    "analyzing": {"analyzed", "failed"},
    "analyzed": {"reprocessing"},
    "failed": {"pending", "reprocessing"},
    "reprocessing": {"analyzing", "failed"},
}


class ResumeService:
    """Business logic for resume upload, versioning, and status."""

    def __init__(
        self,
        candidate_repo: CandidateRepository,
        resume_repo: ResumeRepository,
        version_repo: ResumeVersionRepository,
        status_repo: ResumeStatusRepository,
        event_emitter: IdentityEventEmitter,
    ) -> None:
        """Initialize with required repositories and event emitter.

        Args:
            candidate_repo: Candidate table access.
            resume_repo: Resume table access.
            version_repo: Resume version table access.
            status_repo: Resume status history table access.
            event_emitter: Event emission utility.
        """
        self._candidate_repo = candidate_repo
        self._resume_repo = resume_repo
        self._version_repo = version_repo
        self._status_repo = status_repo
        self._events = event_emitter

    async def create_resume(
        self, resume_data: dict[str, Any],
    ) -> dict[str, Any]:
        """Create a new resume with initial version entry.

        Args:
            resume_data: Validated resume creation data.

        Returns:
            Created resume record.

        Raises:
            NotFoundError: If candidate not found.
        """
        candidate = await self._resolve_candidate(
            resume_data.get("candidate_id"),
        )
        pool = self._resume_repo._pool
        async with transaction(pool) as conn:
            resume = await self._resume_repo.create(resume_data, conn=conn)
            await self._create_initial_version(resume, conn)
        await self._events.emit_resume_stored(resume, candidate)
        logger.info(
            "Resume created",
            extra={"resume_id": resume["id"], "candidate_id": candidate["id"]},
        )
        return resume

    async def get_resume(self, public_id: str) -> dict[str, Any]:
        """Get resume by public_id.

        Args:
            public_id: Resume ULID public identifier.

        Returns:
            Resume record.

        Raises:
            NotFoundError: If resume not found.
        """
        resume = await self._resume_repo.find_by_public_id(public_id)
        if not resume:
            raise NotFoundError("Resume", public_id)
        return resume

    async def update_analysis_status(
        self,
        resume_id: int,
        new_status: str,
        changed_by: Optional[int] = None,
        queue_position: Optional[int] = None,
    ) -> dict[str, Any]:
        """Update resume analysis status with validation.

        Args:
            resume_id: Internal BIGINT resume ID.
            new_status: Target analysis status.
            changed_by: Optional user who triggered the change.
            queue_position: Optional queue position.

        Returns:
            Updated resume record.

        Raises:
            NotFoundError: If resume not found.
            InvalidStatusTransitionError: If transition is invalid.
        """
        resume = await self._resume_repo.find_by_id(resume_id)
        if not resume:
            raise NotFoundError("Resume", str(resume_id))
        _validate_status_transition(resume["analysis_status"], new_status)
        pool = self._resume_repo._pool
        async with transaction(pool) as conn:
            updated = await self._resume_repo.update_analysis_status(
                resume_id, new_status, queue_position, conn=conn,
            )
            await self._status_repo.create(
                {
                    "resume_id": resume_id,
                    "previous_status": resume["analysis_status"],
                    "new_status": new_status,
                    "changed_by": changed_by,
                },
                conn=conn,
            )
        return updated

    async def list_versions(
        self, resume_public_id: str,
    ) -> list[dict[str, Any]]:
        """List all versions for a resume.

        Args:
            resume_public_id: Resume ULID public identifier.

        Returns:
            List of version records.

        Raises:
            NotFoundError: If resume not found.
        """
        resume = await self.get_resume(resume_public_id)
        return await self._version_repo.find_by_resume_id(resume["id"])

    async def _create_initial_version(
        self, resume: dict[str, Any], conn: Any,
    ) -> None:
        """Create version 1 entry for a new resume."""
        await self._version_repo.create(
            {
                "resume_id": resume["id"],
                "version_number": 1,
                "file_url": resume.get("original_file_url"),
                "file_name": resume.get("original_file_name"),
                "change_reason": "Initial upload",
            },
            conn=conn,
        )

    async def _resolve_candidate(
        self, candidate_id: Optional[int],
    ) -> dict[str, Any]:
        """Look up candidate by internal id or raise NotFoundError."""
        if candidate_id is None:
            raise NotFoundError("Candidate", "None")
        candidate = await self._candidate_repo.find_by_id(candidate_id)
        if not candidate:
            raise NotFoundError("Candidate", str(candidate_id))
        return candidate


def _validate_status_transition(
    current_status: str, target_status: str,
) -> None:
    """Validate that a status transition is allowed."""
    allowed = VALID_STATUS_TRANSITIONS.get(current_status, set())
    if target_status not in allowed:
        raise InvalidStatusTransitionError(current_status, target_status)
