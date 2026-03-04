"""Health endpoint integration tests.

Tests GET /v1/health. Documents known production code issues.
"""

from unittest.mock import patch

import pytest


class TestHealthEndpoint:
    """Tests for GET /v1/health.

    Known issue: HealthResponse model requires version, checks,
    uptime_seconds fields but the endpoint passes status, service,
    is_database_connected. This causes a Pydantic ValidationError
    at runtime.
    """

    @pytest.mark.xfail(
        reason="HealthResponse model fields mismatch endpoint kwargs",
        strict=True,
    )
    async def test_health_returns_200_when_db_healthy(self, client):
        """Health check should return 200 when DB is healthy."""
        with patch(
            "app.api.v1.endpoints.health.check_database_health",
            return_value=True,
        ):
            response = await client.get("/v1/health")
        assert response.status_code == 200
        assert response.json()["data"]["status"] == "healthy"
