"""V1 Router Aggregator.

Collects all v1 endpoint routers into a single APIRouter
that gets mounted on the FastAPI app.
"""

from fastapi import APIRouter

from app.api.v1.endpoints.candidate_emails import router as emails_router
from app.api.v1.endpoints.candidate_profiles import router as profiles_router
from app.api.v1.endpoints.candidates import router as candidates_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.internal import router as internal_router
from app.api.v1.endpoints.org_candidates import router as org_candidates_router
from app.api.v1.endpoints.resume_versions import router as versions_router
from app.api.v1.endpoints.resumes import router as resumes_router
from app.api.v1.endpoints.search import router as search_router
from app.api.v1.endpoints.work_preferences import router as prefs_router

v1_router = APIRouter(prefix="/v1")

v1_router.include_router(candidates_router)
v1_router.include_router(profiles_router)
v1_router.include_router(emails_router)
v1_router.include_router(prefs_router)
v1_router.include_router(resumes_router)
v1_router.include_router(versions_router)
v1_router.include_router(org_candidates_router)
v1_router.include_router(search_router)
v1_router.include_router(internal_router)
v1_router.include_router(health_router)
