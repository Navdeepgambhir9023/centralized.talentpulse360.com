"""Dependency Injection for identity-service.

Provides FastAPI Depends() callables that construct repository,
service, and event emitter instances from the shared connection pool.
"""

from typing import AsyncGenerator

import asyncpg
from fastapi import Request

from app.core.config import get_settings
from app.events.emitter import IdentityEventEmitter
from app.repositories.candidate_email_repo import CandidateEmailRepository
from app.repositories.candidate_profile_repo import CandidateProfileRepository
from app.repositories.candidate_repo import CandidateRepository
from app.repositories.org_candidate_repo import OrgCandidateRepository
from app.repositories.pool_index_repo import PoolIndexRepository
from app.repositories.resume_repo import ResumeRepository
from app.repositories.resume_status_repo import ResumeStatusRepository
from app.repositories.resume_version_repo import ResumeVersionRepository
from app.repositories.search_index_repo import SearchIndexRepository
from app.repositories.work_preferences_repo import WorkPreferencesRepository
from app.services.candidate_email_service import CandidateEmailService
from app.services.candidate_profile_service import CandidateProfileService
from app.services.candidate_service import CandidateService
from app.services.deduplication_service import DeduplicationService
from app.services.org_candidate_service import OrgCandidateService
from app.services.resume_service import ResumeService
from app.services.search_index_service import SearchIndexService
from app.services.work_preferences_service import WorkPreferencesService


async def get_db_pool(request: Request) -> asyncpg.Pool:
    """Retrieve the asyncpg connection pool from app state.

    Args:
        request: Current FastAPI request.

    Returns:
        asyncpg connection pool.
    """
    return request.app.state.db_pool


async def get_redis(request: Request):
    """Retrieve Redis client from app state.

    Args:
        request: Current FastAPI request.

    Returns:
        Redis client instance.
    """
    return request.app.state.redis


async def get_event_emitter(request: Request) -> IdentityEventEmitter:
    """Build IdentityEventEmitter from app state.

    Args:
        request: Current FastAPI request.

    Returns:
        IdentityEventEmitter instance.
    """
    return request.app.state.event_emitter


# --- Repository factories ---

async def get_candidate_repo(request: Request) -> CandidateRepository:
    """Build CandidateRepository."""
    return CandidateRepository(request.app.state.db_pool)


async def get_profile_repo(request: Request) -> CandidateProfileRepository:
    """Build CandidateProfileRepository."""
    return CandidateProfileRepository(request.app.state.db_pool)


async def get_email_repo(request: Request) -> CandidateEmailRepository:
    """Build CandidateEmailRepository."""
    return CandidateEmailRepository(request.app.state.db_pool)


async def get_resume_repo(request: Request) -> ResumeRepository:
    """Build ResumeRepository."""
    return ResumeRepository(request.app.state.db_pool)


async def get_version_repo(request: Request) -> ResumeVersionRepository:
    """Build ResumeVersionRepository."""
    return ResumeVersionRepository(request.app.state.db_pool)


async def get_status_repo(request: Request) -> ResumeStatusRepository:
    """Build ResumeStatusRepository."""
    return ResumeStatusRepository(request.app.state.db_pool)


async def get_preferences_repo(
    request: Request,
) -> WorkPreferencesRepository:
    """Build WorkPreferencesRepository."""
    return WorkPreferencesRepository(request.app.state.db_pool)


async def get_org_candidate_repo(
    request: Request,
) -> OrgCandidateRepository:
    """Build OrgCandidateRepository."""
    return OrgCandidateRepository(request.app.state.db_pool)


async def get_search_repo(request: Request) -> SearchIndexRepository:
    """Build SearchIndexRepository."""
    return SearchIndexRepository(request.app.state.db_pool)


async def get_pool_repo(request: Request) -> PoolIndexRepository:
    """Build PoolIndexRepository."""
    return PoolIndexRepository(request.app.state.db_pool)


# --- Service factories ---

async def get_candidate_service(request: Request) -> CandidateService:
    """Build CandidateService with injected dependencies."""
    pool = request.app.state.db_pool
    return CandidateService(
        CandidateRepository(pool), CandidateProfileRepository(pool),
        CandidateEmailRepository(pool), request.app.state.event_emitter,
    )


async def get_candidate_profile_service(
    request: Request,
) -> CandidateProfileService:
    """Build CandidateProfileService."""
    pool = request.app.state.db_pool
    return CandidateProfileService(
        CandidateRepository(pool), CandidateProfileRepository(pool),
        request.app.state.event_emitter,
    )


async def get_candidate_email_service(
    request: Request,
) -> CandidateEmailService:
    """Build CandidateEmailService."""
    pool = request.app.state.db_pool
    return CandidateEmailService(
        CandidateRepository(pool), CandidateEmailRepository(pool),
    )


async def get_resume_service(request: Request) -> ResumeService:
    """Build ResumeService."""
    pool = request.app.state.db_pool
    return ResumeService(
        CandidateRepository(pool), ResumeRepository(pool),
        ResumeVersionRepository(pool), ResumeStatusRepository(pool),
        request.app.state.event_emitter,
    )


async def get_work_preferences_service(
    request: Request,
) -> WorkPreferencesService:
    """Build WorkPreferencesService."""
    pool = request.app.state.db_pool
    return WorkPreferencesService(
        CandidateRepository(pool), WorkPreferencesRepository(pool),
        request.app.state.event_emitter,
    )


async def get_org_candidate_service(
    request: Request,
) -> OrgCandidateService:
    """Build OrgCandidateService."""
    pool = request.app.state.db_pool
    return OrgCandidateService(
        CandidateRepository(pool), OrgCandidateRepository(pool),
        request.app.state.event_emitter,
    )


async def get_search_index_service(
    request: Request,
) -> SearchIndexService:
    """Build SearchIndexService."""
    pool = request.app.state.db_pool
    return SearchIndexService(
        SearchIndexRepository(pool), PoolIndexRepository(pool),
        CandidateRepository(pool), request.app.state.event_emitter,
    )


async def get_deduplication_service(
    request: Request,
) -> DeduplicationService:
    """Build DeduplicationService."""
    pool = request.app.state.db_pool
    return DeduplicationService(
        CandidateRepository(pool), CandidateEmailRepository(pool),
        request.app.state.event_emitter,
    )
