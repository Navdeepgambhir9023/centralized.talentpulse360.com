"""Tests for app.services.org_candidate_service."""

from unittest.mock import AsyncMock

import pytest

from tp360_shared.errors.exceptions import ConflictError, NotFoundError
from tp360_shared.models.pagination import OffsetPagination, PaginatedResult

from app.services.org_candidate_service import OrgCandidateService

from tests.conftest import sample_candidate


SAMPLE_LINK = {
    "id": 40,
    "public_id": "ocn_01TEST",
    "organization_id": 5,
    "candidate_id": 1,
    "source": "headhunted",
}


@pytest.fixture()
def service(mock_candidate_repo, mock_org_candidate_repo, mock_event_emitter):
    return OrgCandidateService(
        mock_candidate_repo, mock_org_candidate_repo, mock_event_emitter,
    )


class TestLinkCandidate:
    @pytest.mark.asyncio
    async def test_success(
        self, service, mock_candidate_repo, mock_org_candidate_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_org_candidate_repo.find_by_org_and_candidate = AsyncMock(
            return_value=None,
        )
        mock_org_candidate_repo.create = AsyncMock(return_value=SAMPLE_LINK)

        result = await service.link_candidate(5, "cnd_01TEST", "headhunted")
        assert result["organization_id"] == 5

    @pytest.mark.asyncio
    async def test_already_linked_raises(
        self, service, mock_candidate_repo, mock_org_candidate_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_org_candidate_repo.find_by_org_and_candidate = AsyncMock(
            return_value=SAMPLE_LINK,
        )
        with pytest.raises(ConflictError):
            await service.link_candidate(5, "cnd_01TEST", "headhunted")

    @pytest.mark.asyncio
    async def test_candidate_not_found(
        self, service, mock_candidate_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.link_candidate(5, "cnd_MISSING", "api")


class TestListByOrganization:
    @pytest.mark.asyncio
    async def test_returns_results(
        self, service, mock_org_candidate_repo,
    ):
        mock_org_candidate_repo.find_by_organization = AsyncMock(
            return_value=[SAMPLE_LINK],
        )
        pagination = OffsetPagination(page=1, per_page=20)
        result = await service.list_by_organization(5, pagination)
        assert len(result) == 1
