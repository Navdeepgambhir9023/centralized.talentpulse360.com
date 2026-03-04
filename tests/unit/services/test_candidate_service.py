"""Tests for app.services.candidate_service — CandidateService."""

from unittest.mock import AsyncMock, patch

import pytest

from tp360_shared.errors.exceptions import NotFoundError

from app.core.exceptions import CandidateDuplicateError
from app.services.candidate_service import CandidateService

from tests.conftest import sample_candidate


@pytest.fixture()
def service(
    mock_candidate_repo, mock_profile_repo,
    mock_email_repo, mock_event_emitter,
):
    return CandidateService(
        mock_candidate_repo, mock_profile_repo,
        mock_email_repo, mock_event_emitter,
    )


class TestCreateCandidate:
    @pytest.mark.asyncio
    async def test_success(self, service, mock_candidate_repo):
        mock_candidate_repo.find_by_email = AsyncMock(return_value=None)
        created = sample_candidate()
        mock_candidate_repo.create = AsyncMock(return_value=created)
        mock_candidate_repo._pool.acquire = AsyncMock()

        with patch(
            "app.services.candidate_service.transaction",
        ) as mock_tx:
            conn = AsyncMock()
            mock_tx.return_value.__aenter__ = AsyncMock(return_value=conn)
            mock_tx.return_value.__aexit__ = AsyncMock(return_value=None)

            result = await service.create_candidate(
                {"email": "alice@example.com", "name": "Alice Smith"},
            )

        assert result["public_id"] == "cnd_01TEST"

    @pytest.mark.asyncio
    async def test_duplicate_raises(self, service, mock_candidate_repo):
        existing = sample_candidate()
        mock_candidate_repo.find_by_email = AsyncMock(
            return_value=existing,
        )

        with pytest.raises(CandidateDuplicateError):
            await service.create_candidate(
                {"email": "alice@example.com", "name": "Alice"},
            )


class TestGetCandidate:
    @pytest.mark.asyncio
    async def test_found(self, service, mock_candidate_repo):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        result = await service.get_candidate("cnd_01TEST")
        assert result["email"] == "alice@example.com"

    @pytest.mark.asyncio
    async def test_not_found(self, service, mock_candidate_repo):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=None,
        )
        with pytest.raises(NotFoundError):
            await service.get_candidate("cnd_MISSING")


class TestUpdateCandidate:
    @pytest.mark.asyncio
    async def test_update_success(self, service, mock_candidate_repo):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        updated = sample_candidate({"name": "Alice Updated"})
        mock_candidate_repo.update = AsyncMock(return_value=updated)

        result = await service.update_candidate(
            "cnd_01TEST", {"name": "Alice Updated"},
        )
        assert result["name"] == "Alice Updated"

    @pytest.mark.asyncio
    async def test_empty_update_returns_original(
        self, service, mock_candidate_repo,
    ):
        original = sample_candidate()
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=original,
        )
        result = await service.update_candidate("cnd_01TEST", {})
        assert result == original
        mock_candidate_repo.update.assert_not_called()

    @pytest.mark.asyncio
    async def test_none_values_stripped(
        self, service, mock_candidate_repo,
    ):
        original = sample_candidate()
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=original,
        )
        result = await service.update_candidate(
            "cnd_01TEST", {"name": None, "phone": None},
        )
        assert result == original
