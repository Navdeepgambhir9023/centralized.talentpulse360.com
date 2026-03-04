"""API integration test fixtures.

Provides mock services and an httpx AsyncClient with
dependency overrides for endpoint integration testing.
"""

from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.deps import (
    get_candidate_email_service,
    get_candidate_profile_service,
    get_candidate_service,
    get_db_pool,
    get_org_candidate_service,
    get_resume_service,
    get_search_index_service,
    get_work_preferences_service,
)
from app.main import create_app

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture()
def mock_candidate_svc() -> AsyncMock:
    """Mocked CandidateService for endpoint tests."""
    return AsyncMock()


@pytest.fixture()
def mock_profile_svc() -> AsyncMock:
    """Mocked CandidateProfileService."""
    return AsyncMock()


@pytest.fixture()
def mock_email_svc() -> AsyncMock:
    """Mocked CandidateEmailService."""
    return AsyncMock()


@pytest.fixture()
def mock_resume_svc() -> AsyncMock:
    """Mocked ResumeService."""
    return AsyncMock()


@pytest.fixture()
def mock_prefs_svc() -> AsyncMock:
    """Mocked WorkPreferencesService."""
    return AsyncMock()


@pytest.fixture()
def mock_org_svc() -> AsyncMock:
    """Mocked OrgCandidateService."""
    return AsyncMock()


@pytest.fixture()
def mock_search_svc() -> AsyncMock:
    """Mocked SearchIndexService."""
    return AsyncMock()


@pytest.fixture()
def test_app(
    mock_candidate_svc,
    mock_profile_svc,
    mock_email_svc,
    mock_resume_svc,
    mock_prefs_svc,
    mock_org_svc,
    mock_search_svc,
):
    """FastAPI app with all service deps overridden."""
    app = create_app()
    pool_mock = AsyncMock()
    pool_mock.fetchval = AsyncMock(return_value=1)

    overrides = {
        get_db_pool: lambda: pool_mock,
        get_candidate_service: lambda: mock_candidate_svc,
        get_candidate_profile_service: lambda: mock_profile_svc,
        get_candidate_email_service: lambda: mock_email_svc,
        get_resume_service: lambda: mock_resume_svc,
        get_work_preferences_service: lambda: mock_prefs_svc,
        get_org_candidate_service: lambda: mock_org_svc,
        get_search_index_service: lambda: mock_search_svc,
    }
    app.dependency_overrides.update(overrides)
    yield app
    app.dependency_overrides.clear()


@pytest.fixture()
async def client(test_app) -> AsyncClient:
    """httpx AsyncClient bound to test app."""
    transport = ASGITransport(app=test_app)
    async with AsyncClient(
        transport=transport, base_url="http://test",
    ) as ac:
        yield ac
