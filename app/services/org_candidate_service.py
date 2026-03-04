"""Organization Candidate Service.

Domain: Identity
Writes to: organization_candidates
Reads from: candidates, organization_candidates
Emits: candidate.linked_to_org
"""

import logging
from typing import Any, Optional

from tp360_shared.errors.exceptions import ConflictError, NotFoundError

from tp360_shared.models.pagination import OffsetPagination

from app.events.emitter import IdentityEventEmitter
from app.repositories.candidate_repo import CandidateRepository
from app.repositories.org_candidate_repo import OrgCandidateRepository

logger = logging.getLogger(__name__)


class OrgCandidateService:
    """Business logic for linking candidates to organizations."""

    def __init__(
        self,
        candidate_repo: CandidateRepository,
        org_candidate_repo: OrgCandidateRepository,
        event_emitter: IdentityEventEmitter,
    ) -> None:
        """Initialize with required repositories and event emitter.

        Args:
            candidate_repo: Candidate table access.
            org_candidate_repo: Organization-candidate link access.
            event_emitter: Event emission utility.
        """
        self._candidate_repo = candidate_repo
        self._org_candidate_repo = org_candidate_repo
        self._events = event_emitter

    async def link_candidate(
        self, organization_id: int, candidate_public_id: str, source: str,
    ) -> dict[str, Any]:
        """Link a candidate to an organization.

        Args:
            organization_id: Internal org BIGINT ID.
            candidate_public_id: Candidate ULID public identifier.
            source: Recruitment source label.

        Returns:
            Created org-candidate link record.

        Raises:
            NotFoundError: If candidate not found.
            ConflictError: If link already exists.
        """
        candidate = await self._resolve_candidate(candidate_public_id)
        existing = await self._org_candidate_repo.find_by_org_and_candidate(
            organization_id, candidate["id"],
        )
        if existing:
            raise ConflictError(
                "Candidate is already linked to this organization",
            )
        link = await self._org_candidate_repo.create({
            "organization_id": organization_id,
            "candidate_id": candidate["id"],
            "source": source,
        })
        await self._events.emit_candidate_linked_to_org(
            candidate["id"], organization_id,
        )
        logger.info(
            "Candidate linked to org",
            extra={
                "candidate_id": candidate["id"],
                "organization_id": organization_id,
            },
        )
        return link

    async def list_by_organization(
        self, organization_id: int, pagination: OffsetPagination,
    ) -> list[dict[str, Any]]:
        """List candidates linked to an organization.

        Args:
            organization_id: Internal org BIGINT ID.
            pagination: OffsetPagination instance.

        Returns:
            List of org-candidate link records.
        """
        return await self._org_candidate_repo.find_by_organization(
            organization_id, pagination,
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
