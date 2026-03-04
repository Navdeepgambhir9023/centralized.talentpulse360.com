"""Identity-service test configuration and shared fixtures.

Provides mocked repositories, services, event emitter, and
an httpx AsyncClient for endpoint integration tests.
"""

import asyncio
from typing import Any, AsyncGenerator, Optional
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from tp360_shared.events.emitter import EventEmitter

from app.events.emitter import IdentityEventEmitter


@pytest.fixture(scope="session")
def event_loop():
    """Create a session-scoped event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture()
def mock_pool() -> AsyncMock:
    """Mocked asyncpg connection pool."""
    pool = AsyncMock()
    pool.acquire = AsyncMock()
    pool.release = AsyncMock()
    pool.close = AsyncMock()
    pool.fetchval = AsyncMock(return_value=1)
    return pool


@pytest.fixture()
def mock_conn() -> AsyncMock:
    """Mocked asyncpg connection with transaction support."""
    conn = AsyncMock()
    conn.fetchrow = AsyncMock()
    conn.fetch = AsyncMock(return_value=[])
    conn.fetchval = AsyncMock()
    conn.execute = AsyncMock()
    tx = MagicMock()
    tx.__aenter__ = AsyncMock(return_value=None)
    tx.__aexit__ = AsyncMock(return_value=None)
    conn.transaction = MagicMock(return_value=tx)
    return conn


@pytest.fixture()
def mock_event_emitter() -> IdentityEventEmitter:
    """Mocked identity event emitter with all methods as AsyncMock."""
    shared = AsyncMock(spec=EventEmitter)
    shared.emit = AsyncMock(return_value="evt_01TEST")
    emitter = IdentityEventEmitter(shared)
    return emitter


@pytest.fixture()
def mock_candidate_repo() -> AsyncMock:
    """Mocked CandidateRepository."""
    repo = AsyncMock()
    repo._pool = AsyncMock()
    repo._pool.acquire = AsyncMock()
    repo._pool.release = AsyncMock()
    return repo


@pytest.fixture()
def mock_profile_repo() -> AsyncMock:
    """Mocked CandidateProfileRepository."""
    return AsyncMock()


@pytest.fixture()
def mock_email_repo() -> AsyncMock:
    """Mocked CandidateEmailRepository."""
    return AsyncMock()


@pytest.fixture()
def mock_resume_repo() -> AsyncMock:
    """Mocked ResumeRepository."""
    repo = AsyncMock()
    repo._pool = AsyncMock()
    repo._pool.acquire = AsyncMock()
    repo._pool.release = AsyncMock()
    return repo


@pytest.fixture()
def mock_version_repo() -> AsyncMock:
    """Mocked ResumeVersionRepository."""
    return AsyncMock()


@pytest.fixture()
def mock_status_repo() -> AsyncMock:
    """Mocked ResumeStatusRepository."""
    return AsyncMock()


@pytest.fixture()
def mock_preferences_repo() -> AsyncMock:
    """Mocked WorkPreferencesRepository."""
    return AsyncMock()


@pytest.fixture()
def mock_org_candidate_repo() -> AsyncMock:
    """Mocked OrgCandidateRepository."""
    return AsyncMock()


@pytest.fixture()
def mock_search_repo() -> AsyncMock:
    """Mocked SearchIndexRepository."""
    return AsyncMock()


@pytest.fixture()
def mock_pool_repo() -> AsyncMock:
    """Mocked PoolIndexRepository."""
    return AsyncMock()


def sample_candidate(overrides: Optional[dict] = None) -> dict[str, Any]:
    """Build a sample candidate dict for tests."""
    data = {
        "id": 1,
        "public_id": "cnd_01TEST",
        "email": "alice@example.com",
        "name": "Alice Smith",
        "full_name": "Alice Smith",
        "source": "portal",
        "is_active": True,
        "auth_user_id": None,
        "created_at": "2024-01-01T00:00:00Z",
    }
    if overrides:
        data.update(overrides)
    return data


def sample_resume(overrides: Optional[dict] = None) -> dict[str, Any]:
    """Build a sample resume dict for tests."""
    data = {
        "id": 10,
        "public_id": "res_01TEST",
        "candidate_id": 1,
        "original_file_url": "https://s3/resume.pdf",
        "original_file_name": "resume.pdf",
        "analysis_status": "pending",
        "is_active": True,
        "created_at": "2024-01-01T00:00:00Z",
    }
    if overrides:
        data.update(overrides)
    return data
