"""Candidate endpoint integration tests.

Tests POST /v1/candidates, GET /v1/candidates/{id},
PATCH /v1/candidates/{id} using mocked CandidateService.
"""

from datetime import datetime, timezone

import pytest
from tp360_shared.errors.exceptions import NotFoundError

from app.core.exceptions import CandidateDuplicateError

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

CANDIDATE_DATA = {
    "public_id": "cnd_01TEST",
    "name": "Alice Smith",
    "email": "alice@example.com",
    "phone_numbers": [],
    "timezone": None,
    "country": None,
    "city": None,
    "state": None,
    "linkedin_url": None,
    "is_active": True,
    "do_not_call": False,
    "onboarding_completed": False,
    "onboarding_step": None,
    "source": "portal",
    "total_applications": 0,
    "created_at": NOW,
    "updated_at": NOW,
}


class TestCreateCandidate:
    """Tests for POST /v1/candidates."""

    async def test_create_returns_201(self, client, mock_candidate_svc):
        """Successful creation returns 201 with candidate data."""
        mock_candidate_svc.create_candidate.return_value = CANDIDATE_DATA
        response = await client.post(
            "/v1/candidates",
            json={"name": "Alice Smith", "email": "alice@example.com"},
        )
        assert response.status_code == 201
        assert response.json()["data"]["public_id"] == "cnd_01TEST"
        mock_candidate_svc.create_candidate.assert_called_once()

    async def test_duplicate_returns_409(self, client, mock_candidate_svc):
        """Duplicate email raises 409 conflict."""
        mock_candidate_svc.create_candidate.side_effect = (
            CandidateDuplicateError("alice@example.com", "cnd_EXIST")
        )
        response = await client.post(
            "/v1/candidates",
            json={"name": "Alice", "email": "alice@example.com"},
        )
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "CANDIDATE_DUPLICATE"

    async def test_missing_name_returns_422(self, client):
        """Missing required name field returns 422."""
        response = await client.post(
            "/v1/candidates",
            json={"email": "alice@example.com"},
        )
        assert response.status_code == 422

    async def test_invalid_email_returns_422(self, client):
        """Invalid email format returns 422."""
        response = await client.post(
            "/v1/candidates",
            json={"name": "Alice", "email": "not-an-email"},
        )
        assert response.status_code == 422


class TestGetCandidate:
    """Tests for GET /v1/candidates/{public_id}."""

    async def test_found_returns_200(self, client, mock_candidate_svc):
        """Existing candidate returns 200 with data."""
        mock_candidate_svc.get_candidate.return_value = CANDIDATE_DATA
        response = await client.get("/v1/candidates/cnd_01TEST")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["email"] == "alice@example.com"
        assert data["name"] == "Alice Smith"

    async def test_not_found_returns_404(self, client, mock_candidate_svc):
        """Missing candidate returns 404 with error payload."""
        mock_candidate_svc.get_candidate.side_effect = NotFoundError(
            "Candidate", "cnd_NOPE",
        )
        response = await client.get("/v1/candidates/cnd_NOPE")
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


class TestUpdateCandidate:
    """Tests for PATCH /v1/candidates/{public_id}."""

    async def test_patch_returns_200(self, client, mock_candidate_svc):
        """Successful update returns 200 with updated data."""
        updated = {**CANDIDATE_DATA, "name": "Alice Updated"}
        mock_candidate_svc.update_candidate.return_value = updated
        response = await client.patch(
            "/v1/candidates/cnd_01TEST",
            json={"name": "Alice Updated"},
        )
        assert response.status_code == 200
        assert response.json()["data"]["name"] == "Alice Updated"

    async def test_patch_not_found(self, client, mock_candidate_svc):
        """Update on missing candidate returns 404."""
        mock_candidate_svc.update_candidate.side_effect = NotFoundError(
            "Candidate", "cnd_NOPE",
        )
        response = await client.patch(
            "/v1/candidates/cnd_NOPE",
            json={"name": "New Name"},
        )
        assert response.status_code == 404
