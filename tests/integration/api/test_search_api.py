"""Search endpoint integration tests.

Tests GET /v1/search/candidates and GET /v1/search/pool
using mocked SearchIndexService.
"""

from datetime import datetime, timezone

import pytest

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

SEARCH_ITEM = {
    "public_id": "si_01TEST",
    "candidate_public_id": "cnd_01TEST",
    "resume_public_id": "res_01TEST",
    "name": "Alice Smith",
    "email": "alice@example.com",
    "primary_role": "Software Engineer",
    "skills": "Python, FastAPI",
    "experience_years": 5.0,
    "current_location": "NYC",
    "headline": "Senior Dev",
    "last_indexed_at": NOW,
}

POOL_ITEM = {
    "public_id": "pi_01TEST",
    "candidate_public_id": "cnd_01TEST",
    "resume_public_id": "res_01TEST",
    "name": "Alice Smith",
    "email": "alice@example.com",
    "primary_role": "Software Engineer",
    "top_skills": [{"name": "Python", "years": 5}],
    "years_experience": 5.0,
    "location": "NYC",
    "country": "US",
    "hiring_status": "new",
    "resume_source": "candidate",
    "last_indexed_at": NOW,
}


class TestSearchCandidates:
    """Tests for GET /v1/search/candidates."""

    async def test_search_returns_results(self, client, mock_search_svc):
        """Full-text search returns 200 with matched items."""
        mock_search_svc.fulltext_search.return_value = [SEARCH_ITEM]
        response = await client.get("/v1/search/candidates?q=python")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["primary_role"] == "Software Engineer"

    async def test_empty_results(self, client, mock_search_svc):
        """Search with no matches returns empty list."""
        mock_search_svc.fulltext_search.return_value = []
        response = await client.get("/v1/search/candidates?q=nonexistent")
        assert response.status_code == 200
        assert response.json()["data"] == []

    async def test_short_query_returns_422(self, client):
        """Query shorter than min_length returns 422."""
        response = await client.get("/v1/search/candidates?q=a")
        assert response.status_code == 422

    async def test_missing_query_returns_422(self, client):
        """Missing required q parameter returns 422."""
        response = await client.get("/v1/search/candidates")
        assert response.status_code == 422

    async def test_pagination_params(self, client, mock_search_svc):
        """Accepts page and per_page query params."""
        mock_search_svc.fulltext_search.return_value = []
        resp = await client.get(
            "/v1/search/candidates?q=python&page=2&per_page=10",
        )
        assert resp.status_code == 200
        meta = resp.json()["meta"]
        assert meta["page"] == 2
        assert meta["per_page"] == 10


class TestBrowsePool:
    """Tests for GET /v1/search/pool."""

    async def test_browse_returns_results(self, client, mock_search_svc):
        """Pool browsing returns 200 with items."""
        mock_search_svc.browse_pool.return_value = [POOL_ITEM]
        response = await client.get("/v1/search/pool")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["hiring_status"] == "new"

    async def test_browse_with_filters(self, client, mock_search_svc):
        """Pool browsing with filters is accepted."""
        mock_search_svc.browse_pool.return_value = []
        response = await client.get(
            "/v1/search/pool?target_role=Engineer&country_code=US",
        )
        assert response.status_code == 200

    async def test_browse_empty(self, client, mock_search_svc):
        """Empty pool returns empty list."""
        mock_search_svc.browse_pool.return_value = []
        response = await client.get("/v1/search/pool")
        assert response.status_code == 200
        assert response.json()["data"] == []
