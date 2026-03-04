"""Tests for app.events.emitter — IdentityEventEmitter."""

import pytest
from unittest.mock import AsyncMock

from tp360_shared.events.emitter import EventEmitter

from app.events.emitter import IdentityEventEmitter
from app.events import types


@pytest.fixture()
def shared_emitter() -> AsyncMock:
    mock = AsyncMock(spec=EventEmitter)
    mock.emit = AsyncMock(return_value="evt_01TEST")
    return mock


@pytest.fixture()
def emitter(shared_emitter) -> IdentityEventEmitter:
    return IdentityEventEmitter(shared_emitter)


class TestEmitCandidateCreated:
    @pytest.mark.asyncio
    async def test_emits_correct_event(self, emitter, shared_emitter):
        candidate = {
            "id": 1, "public_id": "cnd_01X",
            "email": "a@b.com", "full_name": "Alice", "source": "portal",
        }
        await emitter.emit_candidate_created(candidate)
        shared_emitter.emit.assert_called_once()
        call_kwargs = shared_emitter.emit.call_args[1]
        assert call_kwargs["event_type"] == types.CANDIDATE_CREATED
        assert call_kwargs["aggregate_type"] == "candidate"
        assert call_kwargs["aggregate_id"] == 1


class TestEmitProfileUpdated:
    @pytest.mark.asyncio
    async def test_emits_correct_event(self, emitter, shared_emitter):
        await emitter.emit_profile_updated(1, ["headline", "summary"])
        call_kwargs = shared_emitter.emit.call_args[1]
        assert call_kwargs["event_type"] == types.CANDIDATE_PROFILE_UPDATED
        assert call_kwargs["payload"]["changed_fields"] == [
            "headline", "summary",
        ]


class TestEmitCandidateMerged:
    @pytest.mark.asyncio
    async def test_emits_correct_event(self, emitter, shared_emitter):
        await emitter.emit_candidate_merged(1, 2)
        call_kwargs = shared_emitter.emit.call_args[1]
        assert call_kwargs["event_type"] == types.CANDIDATE_MERGED
        assert call_kwargs["payload"]["primary_id"] == 1
        assert call_kwargs["payload"]["duplicate_id"] == 2


class TestEmitCandidateLinkedToOrg:
    @pytest.mark.asyncio
    async def test_emits_correct_event(self, emitter, shared_emitter):
        await emitter.emit_candidate_linked_to_org(1, 5)
        call_kwargs = shared_emitter.emit.call_args[1]
        assert call_kwargs["event_type"] == types.CANDIDATE_LINKED_TO_ORG


class TestEmitResumeStored:
    @pytest.mark.asyncio
    async def test_emits_correct_event(self, emitter, shared_emitter):
        resume = {
            "id": 10, "public_id": "res_01X",
            "original_file_url": "https://s3/r.pdf",
        }
        candidate = {"id": 1}
        await emitter.emit_resume_stored(resume, candidate)
        call_kwargs = shared_emitter.emit.call_args[1]
        assert call_kwargs["event_type"] == types.RESUME_STORED
        assert call_kwargs["aggregate_type"] == "resume"


class TestEmitWorkPreferencesUpdated:
    @pytest.mark.asyncio
    async def test_emits_correct_event(self, emitter, shared_emitter):
        await emitter.emit_work_preferences_updated(1, ["salary"])
        call_kwargs = shared_emitter.emit.call_args[1]
        assert call_kwargs["event_type"] == types.WORK_PREFERENCES_UPDATED


class TestEmitSearchIndexUpdated:
    @pytest.mark.asyncio
    async def test_emits_with_id(self, emitter, shared_emitter):
        await emitter.emit_search_index_updated(1)
        shared_emitter.emit.assert_called_once()

    @pytest.mark.asyncio
    async def test_skips_when_none(self, emitter, shared_emitter):
        await emitter.emit_search_index_updated(None)
        shared_emitter.emit.assert_not_called()
