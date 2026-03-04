"""Resume endpoint integration tests.

Tests POST /v1/resumes, GET /v1/resumes/{id},
and GET /v1/resumes/{id}/versions using mocked ResumeService.
"""

from datetime import datetime, timezone

import pytest
from tp360_shared.errors.exceptions import NotFoundError

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

RESUME_DATA = {
    "public_id": "res_01TEST",
    "candidate_public_id": "cnd_01TEST",
    "job_public_id": None,
    "org_public_id": None,
    "original_file_name": "resume.pdf",
    "file_type": "pdf",
    "file_size": 524288,
    "hiring_status": "new",
    "analysis_status": "pending",
    "pii_masked": False,
    "resume_source": "candidate",
    "is_active": True,
    "created_at": NOW,
    "updated_at": NOW,
}


class TestCreateResume:
    """Tests for POST /v1/resumes."""

    async def test_create_returns_201(self, client, mock_resume_svc):
        """Successful resume creation returns 201."""
        mock_resume_svc.create_resume.return_value = RESUME_DATA
        response = await client.post(
            "/v1/resumes",
            json={
                "candidate_public_id": "cnd_01TEST",
                "source": "candidate",
            },
        )
        assert response.status_code == 201
        assert response.json()["data"]["public_id"] == "res_01TEST"

    async def test_missing_source_returns_422(self, client):
        """Missing required source field returns 422."""
        response = await client.post(
            "/v1/resumes",
            json={"candidate_public_id": "cnd_01TEST"},
        )
        assert response.status_code == 422

    async def test_candidate_not_found(self, client, mock_resume_svc):
        """Creating resume for missing candidate returns 404."""
        mock_resume_svc.create_resume.side_effect = NotFoundError(
            "Candidate", "cnd_NOPE",
        )
        response = await client.post(
            "/v1/resumes",
            json={
                "candidate_public_id": "cnd_NOPE",
                "source": "candidate",
            },
        )
        assert response.status_code == 404


class TestGetResume:
    """Tests for GET /v1/resumes/{public_id}."""

    async def test_found_returns_200(self, client, mock_resume_svc):
        """Existing resume returns 200 with data."""
        mock_resume_svc.get_resume.return_value = RESUME_DATA
        response = await client.get("/v1/resumes/res_01TEST")
        assert response.status_code == 200
        assert response.json()["data"]["analysis_status"] == "pending"

    async def test_not_found_returns_404(self, client, mock_resume_svc):
        """Missing resume returns 404."""
        mock_resume_svc.get_resume.side_effect = NotFoundError(
            "Resume", "res_NOPE",
        )
        response = await client.get("/v1/resumes/res_NOPE")
        assert response.status_code == 404


class TestListVersions:
    """Tests for GET /v1/resumes/{resume_id}/versions."""

    async def test_returns_list(self, client, mock_resume_svc):
        """Listing versions returns 200 with items."""
        mock_resume_svc.list_versions.return_value = [
            {
                "public_id": "rv_01TEST",
                "resume_public_id": "res_01TEST",
                "version_number": 1,
                "change_reason": "initial upload",
                "file_url": "https://s3/resume_v1.pdf",
                "file_name": "resume.pdf",
                "created_at": NOW,
            },
        ]
        response = await client.get("/v1/resumes/res_01TEST/versions")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["version_number"] == 1

    async def test_empty_versions(self, client, mock_resume_svc):
        """Resume with no versions returns empty list."""
        mock_resume_svc.list_versions.return_value = []
        response = await client.get("/v1/resumes/res_01TEST/versions")
        assert response.status_code == 200
        assert response.json()["data"] == []
