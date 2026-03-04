"""Tests for app.services.candidate_email_service."""

from unittest.mock import AsyncMock, patch

import pytest

from tp360_shared.errors.exceptions import NotFoundError, ValidationError

from app.services.candidate_email_service import CandidateEmailService

from tests.conftest import sample_candidate


@pytest.fixture()
def service(mock_candidate_repo, mock_email_repo):
    return CandidateEmailService(mock_candidate_repo, mock_email_repo)


SAMPLE_EMAIL = {
    "id": 20,
    "public_id": "cem_01TEST",
    "candidate_id": 1,
    "email": "alice@example.com",
    "is_primary": True,
    "is_verified": False,
}


class TestListEmails:
    @pytest.mark.asyncio
    async def test_returns_emails(
        self, service, mock_candidate_repo, mock_email_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_email_repo.find_by_candidate_id = AsyncMock(
            return_value=[SAMPLE_EMAIL],
        )
        result = await service.list_emails("cnd_01TEST")
        assert len(result) == 1

    @pytest.mark.asyncio
    async def test_candidate_not_found(
        self, service, mock_candidate_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.list_emails("cnd_MISSING")


class TestAddEmail:
    @pytest.mark.asyncio
    async def test_success(
        self, service, mock_candidate_repo, mock_email_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_email_repo.find_by_candidate_id = AsyncMock(return_value=[])
        new_email = {**SAMPLE_EMAIL, "email": "bob@example.com"}
        mock_email_repo.create = AsyncMock(return_value=new_email)

        result = await service.add_email(
            "cnd_01TEST", {"email": "bob@example.com"},
        )
        assert result["email"] == "bob@example.com"

    @pytest.mark.asyncio
    async def test_duplicate_raises(
        self, service, mock_candidate_repo, mock_email_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_email_repo.find_by_candidate_id = AsyncMock(
            return_value=[SAMPLE_EMAIL],
        )
        with pytest.raises(ValidationError):
            await service.add_email(
                "cnd_01TEST", {"email": "alice@example.com"},
            )


class TestSetPrimary:
    @pytest.mark.asyncio
    async def test_success(
        self, service, mock_candidate_repo, mock_email_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_email_repo.find_by_public_id = AsyncMock(
            return_value=SAMPLE_EMAIL,
        )
        mock_email_repo.clear_primary = AsyncMock()
        mock_email_repo.set_primary = AsyncMock(
            return_value={**SAMPLE_EMAIL, "is_primary": True},
        )

        with patch(
            "app.services.candidate_email_service.transaction",
        ) as mock_tx:
            mock_tx.return_value.__aenter__ = AsyncMock(
                return_value=AsyncMock(),
            )
            mock_tx.return_value.__aexit__ = AsyncMock(return_value=None)

            result = await service.set_primary("cnd_01TEST", "cem_01TEST")
        assert result["is_primary"] is True

    @pytest.mark.asyncio
    async def test_email_not_found(
        self, service, mock_candidate_repo, mock_email_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_email_repo.find_by_public_id = AsyncMock(return_value=None)
        with pytest.raises(NotFoundError):
            await service.set_primary("cnd_01TEST", "cem_MISSING")


class TestMarkVerified:
    @pytest.mark.asyncio
    async def test_success(
        self, service, mock_candidate_repo, mock_email_repo,
    ):
        mock_candidate_repo.find_by_public_id = AsyncMock(
            return_value=sample_candidate(),
        )
        mock_email_repo.find_by_public_id = AsyncMock(
            return_value=SAMPLE_EMAIL,
        )
        verified = {**SAMPLE_EMAIL, "is_verified": True}
        mock_email_repo.mark_verified = AsyncMock(return_value=verified)

        result = await service.mark_verified("cnd_01TEST", "cem_01TEST")
        assert result["is_verified"] is True
