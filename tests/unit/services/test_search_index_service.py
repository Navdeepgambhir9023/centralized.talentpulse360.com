"""Tests for app.services.search_index_service."""

from unittest.mock import AsyncMock

import pytest

from app.services.search_index_service import SearchIndexService


@pytest.fixture()
def service(
    mock_search_repo, mock_pool_repo,
    mock_candidate_repo, mock_event_emitter,
):
    return SearchIndexService(
        mock_search_repo, mock_pool_repo,
        mock_candidate_repo, mock_event_emitter,
    )


class TestFulltextSearch:
    @pytest.mark.asyncio
    async def test_returns_results(self, service, mock_search_repo):
        mock_search_repo.fulltext_search = AsyncMock(
            return_value=[{"name": "Alice"}],
        )
        result = await service.fulltext_search("engineer")
        assert len(result) == 1


class TestBrowsePool:
    @pytest.mark.asyncio
    async def test_returns_results(self, service, mock_pool_repo):
        mock_pool_repo.browse_pool = AsyncMock(
            return_value=[{"name": "Bob"}],
        )
        result = await service.browse_pool()
        assert len(result) == 1


class TestUpsertSearchIndex:
    @pytest.mark.asyncio
    async def test_upserts_and_emits(
        self, service, mock_search_repo, mock_event_emitter,
    ):
        mock_search_repo.upsert_index = AsyncMock(
            return_value={"id": 1, "candidate_id": 42},
        )
        result = await service.upsert_search_index({"candidate_id": 42})
        assert result["candidate_id"] == 42
        mock_event_emitter._emitter.emit.assert_called_once()


class TestUpsertPoolIndex:
    @pytest.mark.asyncio
    async def test_upserts(self, service, mock_pool_repo):
        mock_pool_repo.upsert_index = AsyncMock(
            return_value={"id": 1},
        )
        result = await service.upsert_pool_index({"candidate_id": 42})
        assert result["id"] == 1
