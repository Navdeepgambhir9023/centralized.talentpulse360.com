"""Organization candidates endpoint integration tests.

Tests POST and GET /v1/organizations/{org_id}/candidates
using mocked OrgCandidateService.
"""

from datetime import datetime, timezone

import pytest
from tp360_shared.errors.exceptions import ConflictError, NotFoundError

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

LINK_DATA = {
    "public_id": "oca_01TEST",
    "org_public_id": "org_01TEST",
    "candidate_public_id": "cnd_01TEST",
    "source": "recruiter",
    "notes": None,
    "tags": [],
    "is_active": True,
    "created_at": NOW,
    "updated_at": NOW,
}


class TestLinkCandidate:
    """Tests for POST /v1/organizations/{org_id}/candidates."""

    async def test_link_returns_201(self, client, mock_org_svc):
        """Successful link returns 201."""
        mock_org_svc.link_candidate.return_value = LINK_DATA
        response = await client.post(
            "/v1/organizations/1/candidates",
            json={"candidate_public_id": "cnd_01TEST"},
        )
        assert response.status_code == 201
        data = response.json()["data"]
        assert data["candidate_public_id"] == "cnd_01TEST"

    async def test_already_linked_returns_409(self, client, mock_org_svc):
        """Re-linking candidate returns 409 conflict."""
        mock_org_svc.link_candidate.side_effect = ConflictError(
            "Candidate already linked",
        )
        response = await client.post(
            "/v1/organizations/1/candidates",
            json={"candidate_public_id": "cnd_01TEST"},
        )
        assert response.status_code == 409

    async def test_candidate_not_found(self, client, mock_org_svc):
        """Linking non-existent candidate returns 404."""
        mock_org_svc.link_candidate.side_effect = NotFoundError(
            "Candidate", "cnd_NOPE",
        )
        response = await client.post(
            "/v1/organizations/1/candidates",
            json={"candidate_public_id": "cnd_NOPE"},
        )
        assert response.status_code == 404


class TestListOrgCandidates:
    """Tests for GET /v1/organizations/{org_id}/candidates."""

    async def test_returns_list(self, client, mock_org_svc):
        """Listing org candidates returns 200 with items."""
        mock_org_svc.list_by_organization.return_value = [LINK_DATA]
        response = await client.get("/v1/organizations/1/candidates")
        assert response.status_code == 200
        assert len(response.json()["data"]) == 1

    async def test_pagination_params(self, client, mock_org_svc):
        """Pagination query params are accepted."""
        mock_org_svc.list_by_organization.return_value = []
        response = await client.get(
            "/v1/organizations/1/candidates?page=2&per_page=10",
        )
        assert response.status_code == 200
        meta = response.json()["meta"]
        assert meta["page"] == 2
        assert meta["per_page"] == 10

    async def test_empty_org(self, client, mock_org_svc):
        """Organization with no candidates returns empty list."""
        mock_org_svc.list_by_organization.return_value = []
        response = await client.get("/v1/organizations/99/candidates")
        assert response.status_code == 200
        assert response.json()["data"] == []
