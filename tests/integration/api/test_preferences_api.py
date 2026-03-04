"""Work preferences endpoint integration tests.

Tests GET and PUT /v1/candidates/{id}/work-preferences
using mocked WorkPreferencesService.
"""

from datetime import datetime, timezone

import pytest
from tp360_shared.errors.exceptions import NotFoundError

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

PREFS_DATA = {
    "public_id": "wpr_01TEST",
    "candidate_public_id": "cnd_01TEST",
    "willing_to_relocate": True,
    "work_location_preferences": [],
    "employment_types": ["full_time"],
    "work_arrangement": ["remote"],
    "work_timing": [],
    "work_permit_status": None,
    "work_authorization_countries": [],
    "start_date": None,
    "notice_period_days": 30,
    "available_immediately": False,
    "compensation": None,
    "current_location": None,
    "open_to_travel": False,
    "max_travel_percentage": None,
    "is_active": True,
    "created_at": NOW,
    "updated_at": NOW,
}


class TestGetPreferences:
    """Tests for GET /v1/candidates/{candidate_id}/work-preferences."""

    async def test_found_returns_200(self, client, mock_prefs_svc):
        """Existing preferences return 200 with data."""
        mock_prefs_svc.get_preferences.return_value = PREFS_DATA
        resp = await client.get(
            "/v1/candidates/cnd_01TEST/work-preferences",
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["willing_to_relocate"] is True
        assert data["employment_types"] == ["full_time"]

    async def test_not_found_returns_404(self, client, mock_prefs_svc):
        """Missing candidate returns 404."""
        mock_prefs_svc.get_preferences.side_effect = NotFoundError(
            "Candidate", "cnd_NOPE",
        )
        resp = await client.get(
            "/v1/candidates/cnd_NOPE/work-preferences",
        )
        assert resp.status_code == 404


class TestUpdatePreferences:
    """Tests for PUT /v1/candidates/{candidate_id}/work-preferences."""

    async def test_put_returns_200(self, client, mock_prefs_svc):
        """Successful update returns 200 with updated data."""
        updated = {**PREFS_DATA, "willing_to_relocate": False}
        mock_prefs_svc.update_preferences.return_value = updated
        resp = await client.put(
            "/v1/candidates/cnd_01TEST/work-preferences",
            json={"willing_to_relocate": False},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["willing_to_relocate"] is False

    async def test_update_notice_period(self, client, mock_prefs_svc):
        """Update notice period days returns 200."""
        updated = {**PREFS_DATA, "notice_period_days": 60}
        mock_prefs_svc.update_preferences.return_value = updated
        resp = await client.put(
            "/v1/candidates/cnd_01TEST/work-preferences",
            json={"notice_period_days": 60},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["notice_period_days"] == 60
