"""Tests for app.services.resume_service — ResumeService."""

from unittest.mock import AsyncMock, patch

import pytest

from tp360_shared.errors.exceptions import NotFoundError

from app.core.exceptions import InvalidStatusTransitionError
from app.services.resume_service import (
    VALID_STATUS_TRANSITIONS,
    ResumeService,
    _validate_status_transition,
)

from tests.conftest import sample_candidate, sample_resume


@pytest.fixture()
def service(
    mock_candidate_repo, mock_resume_repo, mock_version_repo,
    mock_status_repo, mock_event_emitter,
):
    return ResumeService(
        mock_candidate_repo, mock_resume_repo,
        mock_version_repo, mock_status_repo, mock_event_emitter,
    )


class TestValidateStatusTransition:
    """Tests for the status transition validation helper."""

    def test_valid_transitions(self):
        for src, targets in VALID_STATUS_TRANSITIONS.items():
            for target in targets:
                _validate_status_transition(src, target)  # no error

    def test_invalid_transition_raises(self):
        with pytest.raises(InvalidStatusTransitionError):
            _validate_status_transition("pending", "analyzed")

    def test_unknown_current_status_raises(self):
        with pytest.raises(InvalidStatusTransitionError):
            _validate_status_transition("unknown", "analyzing")


class TestCreateResume:
    @pytest.mark.asyncio
    async def test_success(
        self, service, mock_candidate_repo, mock_resume_repo,
    ):
        mock_candidate_repo.find_by_id = AsyncMock(
            return_value=sample_candidate(),
        )
        created = sample_resume()
        mock_resume_repo.create = AsyncMock(return_value=created)

        with patch("app.services.resume_service.transaction") as mock_tx:
            conn = AsyncMock()
            mock_tx.return_value.__aenter__ = AsyncMock(return_value=conn)
            mock_tx.return_value.__aexit__ = AsyncMock(return_value=None)

            result = await service.create_resume({"candidate_id": 1})

        assert result["public_id"] == "res_01TEST"

    @pytest.mark.asyncio
    async def test_candidate_not_found(
        self, service, mock_candidate_repo,
    ):
        mock_candidate_repo.find_by_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.create_resume({"candidate_id": 999})


class TestGetResume:
    @pytest.mark.asyncio
    async def test_found(self, service, mock_resume_repo):
        mock_resume_repo.find_by_public_id = AsyncMock(
            return_value=sample_resume(),
        )
        result = await service.get_resume("res_01TEST")
        assert result["candidate_id"] == 1

    @pytest.mark.asyncio
    async def test_not_found(self, service, mock_resume_repo):
        mock_resume_repo.find_by_public_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.get_resume("res_MISSING")


class TestUpdateAnalysisStatus:
    @pytest.mark.asyncio
    async def test_valid_transition(
        self, service, mock_resume_repo, mock_status_repo,
    ):
        mock_resume_repo.find_by_id = AsyncMock(
            return_value=sample_resume({"analysis_status": "pending"}),
        )
        updated = sample_resume({"analysis_status": "queued"})
        mock_resume_repo.update_analysis_status = AsyncMock(
            return_value=updated,
        )

        with patch("app.services.resume_service.transaction") as mock_tx:
            conn = AsyncMock()
            mock_tx.return_value.__aenter__ = AsyncMock(return_value=conn)
            mock_tx.return_value.__aexit__ = AsyncMock(return_value=None)

            result = await service.update_analysis_status(10, "queued")

        assert result["analysis_status"] == "queued"

    @pytest.mark.asyncio
    async def test_invalid_transition_raises(
        self, service, mock_resume_repo,
    ):
        mock_resume_repo.find_by_id = AsyncMock(
            return_value=sample_resume({"analysis_status": "pending"}),
        )
        with pytest.raises(InvalidStatusTransitionError):
            await service.update_analysis_status(10, "analyzed")

    @pytest.mark.asyncio
    async def test_resume_not_found(self, service, mock_resume_repo):
        mock_resume_repo.find_by_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.update_analysis_status(999, "queued")


class TestListVersions:
    @pytest.mark.asyncio
    async def test_returns_versions(
        self, service, mock_resume_repo, mock_version_repo,
    ):
        mock_resume_repo.find_by_public_id = AsyncMock(
            return_value=sample_resume(),
        )
        mock_version_repo.find_by_resume_id = AsyncMock(
            return_value=[{"version_number": 1}],
        )
        result = await service.list_versions("res_01TEST")
        assert len(result) == 1
