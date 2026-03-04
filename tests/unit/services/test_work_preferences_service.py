"""Tests for app.services.work_preferences_service."""

from unittest.mock import AsyncMock

import pytest

from tp360_shared.errors.exceptions import NotFoundError

from app.services.work_preferences_service import WorkPreferencesService

from tests.conftest import sample_candidate


SAMPLE_PREFS = {
    "id": 30,
    "public_id": "cwp_01TEST",
    "candidate_id": 1,
    "email": "alice@example.com",
    "willing_to_relocate": True,
    "employment_types": ["full_time"],
}


@pytest.fixture()
def service(mock_candidate_repo, mock_preferences_repo, mock_event_emitter):
    return WorkPreferencesService(
        mock_candidate_repo, mock_preferences_repo, mock_event_emitter,
    )


class TestGetPreferences:
    @pytest.mark.asyncio
    async def test_found(
        self, service, mock_candidate_repo, mock_preferences_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_preferences_repo.find_by_candidate_id = AsyncMock(
            return_value=SAMPLE_PREFS,
        )
        result = await service.get_preferences("cnd_01TEST")
        assert result["willing_to_relocate"] is True

    @pytest.mark.asyncio
    async def test_candidate_not_found(
        self, service, mock_candidate_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.get_preferences("cnd_MISSING")

    @pytest.mark.asyncio
    async def test_prefs_not_found(
        self, service, mock_candidate_repo, mock_preferences_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_preferences_repo.find_by_candidate_id = AsyncMock(
            return_value=None,
        )
        with pytest.raises(NotFoundError):
            await service.get_preferences("cnd_01TEST")


class TestUpdatePreferences:
    @pytest.mark.asyncio
    async def test_update_existing(
        self, service, mock_candidate_repo, mock_preferences_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_preferences_repo.find_by_candidate_id = AsyncMock(
            return_value=SAMPLE_PREFS,
        )
        updated = {**SAMPLE_PREFS, "willing_to_relocate": False}
        mock_preferences_repo.update = AsyncMock(return_value=updated)

        result = await service.update_preferences(
            "cnd_01TEST", {"willing_to_relocate": False},
        )
        assert result["willing_to_relocate"] is False

    @pytest.mark.asyncio
    async def test_create_when_not_existing(
        self, service, mock_candidate_repo, mock_preferences_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_preferences_repo.find_by_candidate_id = AsyncMock(
            return_value=None,
        )
        mock_preferences_repo.create = AsyncMock(return_value=SAMPLE_PREFS)

        result = await service.update_preferences(
            "cnd_01TEST", {"willing_to_relocate": True},
        )
        assert result["candidate_id"] == 1
