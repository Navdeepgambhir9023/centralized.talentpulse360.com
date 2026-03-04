"""Candidate profile endpoint integration tests.

Tests GET and PATCH /v1/candidates/{id}/profile
using mocked CandidateProfileService.
"""

from datetime import datetime, timezone

import pytest
from tp360_shared.errors.exceptions import NotFoundError

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

PROFILE_DATA = {
    "public_id": "cpf_01TEST",
    "candidate_public_id": "cnd_01TEST",
    "headline": "Senior Engineer",
    "summary": "Builder of things",
    "education": [],
    "experience_summary": [],
    "certifications": [],
    "languages": [],
    "portfolio_urls": [],
    "profile_completeness": 0.4,
    "created_at": NOW,
    "updated_at": NOW,
}


class TestGetProfile:
    """Tests for GET /v1/candidates/{candidate_id}/profile."""

    async def test_found_returns_200(self, client, mock_profile_svc):
        """Existing profile returns 200 with data."""
        mock_profile_svc.get_profile.return_value = PROFILE_DATA
        response = await client.get("/v1/candidates/cnd_01TEST/profile")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["public_id"] == "cpf_01TEST"
        assert data["headline"] == "Senior Engineer"

    async def test_candidate_not_found(self, client, mock_profile_svc):
        """Missing candidate returns 404."""
        mock_profile_svc.get_profile.side_effect = NotFoundError(
            "Candidate", "cnd_NOPE",
        )
        response = await client.get("/v1/candidates/cnd_NOPE/profile")
        assert response.status_code == 404


class TestUpdateProfile:
    """Tests for PATCH /v1/candidates/{candidate_id}/profile."""

    async def test_patch_returns_200(self, client, mock_profile_svc):
        """Successful profile update returns 200."""
        updated = {**PROFILE_DATA, "headline": "Staff Engineer"}
        mock_profile_svc.update_profile.return_value = updated
        response = await client.patch(
            "/v1/candidates/cnd_01TEST/profile",
            json={"headline": "Staff Engineer"},
        )
        assert response.status_code == 200
        assert response.json()["data"]["headline"] == "Staff Engineer"

    async def test_update_education(self, client, mock_profile_svc):
        """Profile update with education array succeeds."""
        education = [{"school": "MIT", "degree": "BS"}]
        updated = {**PROFILE_DATA, "education": education}
        mock_profile_svc.update_profile.return_value = updated
        response = await client.patch(
            "/v1/candidates/cnd_01TEST/profile",
            json={"education": education},
        )
        assert response.status_code == 200
        assert len(response.json()["data"]["education"]) == 1
