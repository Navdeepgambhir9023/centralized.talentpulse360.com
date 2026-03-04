"""Tests for app.services.deduplication_service."""

from unittest.mock import AsyncMock, patch

import pytest

from tp360_shared.errors.exceptions import NotFoundError

from app.core.exceptions import CandidateMergeError
from app.services.deduplication_service import DeduplicationService

from tests.conftest import sample_candidate


@pytest.fixture()
def service(mock_candidate_repo, mock_email_repo, mock_event_emitter):
    return DeduplicationService(
        mock_candidate_repo, mock_email_repo, mock_event_emitter,
    )


class TestFindDuplicates:
    @pytest.mark.asyncio
    async def test_found(self, service, mock_candidate_repo):
        mock_candidate_repo.find_by_email = AsyncMock(
            return_value=sample_candidate(),
        )
        result = await service.find_duplicates("alice@example.com")
        assert len(result) == 1

    @pytest.mark.asyncio
    async def test_no_match_returns_empty(self, service, mock_candidate_repo):
        mock_candidate_repo.find_by_email = AsyncMock(return_value=None)
        result = await service.find_duplicates("nobody@example.com")
        assert result == []


class TestMergeCandidates:
    @pytest.mark.asyncio
    async def test_success(
        self, service, mock_candidate_repo, mock_email_repo,
    ):
        primary = sample_candidate({"id": 1, "public_id": "cnd_01A"})
        duplicate = sample_candidate(
            {"id": 2, "public_id": "cnd_01B", "is_active": True},
        )
        mock_candidate_repo.find_by_public_id = AsyncMock(
            side_effect=[primary, duplicate],
        )
        mock_email_repo.find_by_candidate_id = AsyncMock(return_value=[])
        mock_candidate_repo.update = AsyncMock()
        mock_candidate_repo.find_by_id = AsyncMock(return_value=primary)

        with patch(
            "app.services.deduplication_service.transaction",
        ) as mock_tx:
            conn = AsyncMock()
            mock_tx.return_value.__aenter__ = AsyncMock(return_value=conn)
            mock_tx.return_value.__aexit__ = AsyncMock(return_value=None)

            result = await service.merge_candidates("cnd_01A", "cnd_01B")
        assert result["public_id"] == "cnd_01A"

    @pytest.mark.asyncio
    async def test_self_merge_raises(self, service, mock_candidate_repo):
        c = sample_candidate({"id": 1, "public_id": "cnd_01A"})
        mock_candidate_repo.find_by_public_id = AsyncMock(
            side_effect=[c, c],
        )
        with pytest.raises(CandidateMergeError, match="itself"):
            await service.merge_candidates("cnd_01A", "cnd_01A")

    @pytest.mark.asyncio
    async def test_inactive_duplicate_raises(
        self, service, mock_candidate_repo,
    ):
        primary = sample_candidate({"id": 1, "public_id": "cnd_01A"})
        duplicate = sample_candidate(
            {"id": 2, "public_id": "cnd_01B", "is_active": False},
        )
        mock_candidate_repo.find_by_public_id = AsyncMock(
            side_effect=[primary, duplicate],
        )
        with pytest.raises(CandidateMergeError, match="inactive"):
            await service.merge_candidates("cnd_01A", "cnd_01B")

    @pytest.mark.asyncio
    async def test_not_found_raises(self, service, mock_candidate_repo):
        mock_candidate_repo.find_by_public_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.merge_candidates("cnd_MISSING", "cnd_01B")
