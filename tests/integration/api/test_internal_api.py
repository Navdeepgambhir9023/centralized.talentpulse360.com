"""Internal endpoint integration tests.

Tests service-to-service endpoints under /v1/internal
using mocked services.
"""

from datetime import datetime, timezone

import pytest
from tp360_shared.errors.exceptions import NotFoundError

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

CANDIDATE_DATA = {
    "public_id": "cnd_01TEST",
    "name": "Alice Smith",
    "email": "alice@example.com",
    "phone_numbers": [],
    "is_active": True,
    "do_not_call": False,
    "onboarding_completed": False,
    "onboarding_step": None,
    "source": "portal",
    "total_applications": 0,
    "created_at": NOW,
    "updated_at": NOW,
}

RESUME_DATA = {
    "public_id": "res_01TEST",
    "candidate_public_id": "cnd_01TEST",
    "original_file_name": "resume.pdf",
    "file_type": "pdf",
    "file_size": 524288,
    "hiring_status": "new",
    "analysis_status": "pending",
    "pii_masked": False,
    "is_active": True,
    "created_at": NOW,
    "updated_at": NOW,
}


class TestResolveByEmail:
    """Tests for GET /v1/internal/candidates/by-email/{email}."""

    async def test_found(self, client, mock_candidate_svc):
        """Resolving an existing email returns candidate data."""
        repo_mock = mock_candidate_svc._candidate_repo
        repo_mock.find_by_email.return_value = CANDIDATE_DATA
        response = await client.get(
            "/v1/internal/candidates/by-email/alice@example.com",
        )
        assert response.status_code == 200
        assert response.json()["data"]["public_id"] == "cnd_01TEST"

    @pytest.mark.xfail(
        reason="DataResponse(data=None) fails: data field requires dict",
        strict=True,
    )
    async def test_not_found_returns_null_data(
        self, client, mock_candidate_svc,
    ):
        """Non-existent email should return data=null."""
        mock_candidate_svc._candidate_repo.find_by_email.return_value = None
        response = await client.get(
            "/v1/internal/candidates/by-email/ghost@example.com",
        )
        assert response.status_code == 200
        assert response.json()["data"] is None


class TestInternalGetCandidate:
    """Tests for GET /v1/internal/candidates/{public_id}."""

    async def test_found(self, client, mock_candidate_svc):
        """Internal candidate lookup returns 200."""
        mock_candidate_svc.get_candidate.return_value = CANDIDATE_DATA
        response = await client.get("/v1/internal/candidates/cnd_01TEST")
        assert response.status_code == 200
        assert response.json()["data"]["email"] == "alice@example.com"

    async def test_not_found(self, client, mock_candidate_svc):
        """Missing candidate returns 404."""
        mock_candidate_svc.get_candidate.side_effect = NotFoundError(
            "Candidate", "cnd_NOPE",
        )
        response = await client.get("/v1/internal/candidates/cnd_NOPE")
        assert response.status_code == 404


class TestInternalGetResume:
    """Tests for GET /v1/internal/resumes/{public_id}."""

    async def test_found(self, client, mock_resume_svc):
        """Internal resume lookup returns 200."""
        mock_resume_svc.get_resume.return_value = RESUME_DATA
        response = await client.get("/v1/internal/resumes/res_01TEST")
        assert response.status_code == 200
        assert response.json()["data"]["public_id"] == "res_01TEST"

    async def test_not_found(self, client, mock_resume_svc):
        """Missing resume returns 404."""
        mock_resume_svc.get_resume.side_effect = NotFoundError(
            "Resume", "res_NOPE",
        )
        response = await client.get("/v1/internal/resumes/res_NOPE")
        assert response.status_code == 404
