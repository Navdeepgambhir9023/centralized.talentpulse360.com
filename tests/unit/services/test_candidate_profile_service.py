"""Tests for app.services.candidate_profile_service."""

from unittest.mock import AsyncMock

import pytest

from tp360_shared.errors.exceptions import NotFoundError

from app.services.candidate_profile_service import CandidateProfileService

from tests.conftest import sample_candidate


@pytest.fixture()
def service(mock_candidate_repo, mock_profile_repo, mock_event_emitter):
    return CandidateProfileService(
        mock_candidate_repo, mock_profile_repo, mock_event_emitter,
    )


SAMPLE_PROFILE = {
    "id": 5,
    "public_id": "cpf_01TEST",
    "candidate_id": 1,
    "headline": "Engineer",
    "summary": None,
    "profile_completeness": 0.5,
}


class TestGetProfile:
    @pytest.mark.asyncio
    async def test_found(self, service, mock_candidate_repo, mock_profile_repo):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_profile_repo.find_by_candidate_id = AsyncMock(
            return_value=SAMPLE_PROFILE,
        )
        result = await service.get_profile("cnd_01TEST")
        assert result["headline"] == "Engineer"

    @pytest.mark.asyncio
    async def test_candidate_not_found(
        self, service, mock_candidate_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.get_profile("cnd_MISSING")

    @pytest.mark.asyncio
    async def test_profile_not_found(
        self, service, mock_candidate_repo, mock_profile_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_profile_repo.find_by_candidate_id = AsyncMock(
            return_value=None,
        )
        with pytest.raises(NotFoundError):
            await service.get_profile("cnd_01TEST")


class TestUpdateProfile:
    @pytest.mark.asyncio
    async def test_update_success(
        self, service, mock_candidate_repo, mock_profile_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_profile_repo.find_by_candidate_id = AsyncMock(
            return_value=SAMPLE_PROFILE,
        )
        updated = {**SAMPLE_PROFILE, "headline": "Senior Engineer"}
        mock_profile_repo.update = AsyncMock(return_value=updated)

        result = await service.update_profile(
            "cnd_01TEST", {"headline": "Senior Engineer"},
        )
        assert result["headline"] == "Senior Engineer"

    @pytest.mark.asyncio
    async def test_empty_update_returns_original(
        self, service, mock_candidate_repo, mock_profile_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_profile_repo.find_by_candidate_id = AsyncMock(
            return_value=SAMPLE_PROFILE,
        )
        result = await service.update_profile("cnd_01TEST", {})
        assert result == SAMPLE_PROFILE
        mock_profile_repo.update.assert_not_called()

    @pytest.mark.asyncio
    async def test_emits_profile_updated_event(
        self, service, mock_candidate_repo,
        mock_profile_repo, mock_event_emitter,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_profile_repo.find_by_candidate_id = AsyncMock(
            return_value=SAMPLE_PROFILE,
        )
        mock_profile_repo.update = AsyncMock(return_value=SAMPLE_PROFILE)

        await service.update_profile("cnd_01TEST", {"headline": "X"})
        mock_event_emitter._emitter.emit.assert_called_once()
