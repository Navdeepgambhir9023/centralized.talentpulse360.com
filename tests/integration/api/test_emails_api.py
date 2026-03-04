"""Candidate emails endpoint integration tests.

Tests GET, POST, set-primary, and verify endpoints under
/v1/candidates/{id}/emails using mocked CandidateEmailService.
"""

from datetime import datetime, timezone

import pytest
from tp360_shared.errors.exceptions import ConflictError, NotFoundError

NOW = datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

EMAIL_DATA = {
    "public_id": "cem_01TEST",
    "email": "alice@example.com",
    "source": "portal",
    "is_primary": True,
    "is_verified": False,
    "verified_at": None,
    "created_at": NOW,
}


class TestListEmails:
    """Tests for GET /v1/candidates/{candidate_id}/emails."""

    async def test_returns_list(self, client, mock_email_svc):
        """Listing emails returns 200 with items."""
        mock_email_svc.list_emails.return_value = [EMAIL_DATA]
        response = await client.get("/v1/candidates/cnd_01TEST/emails")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["email"] == "alice@example.com"

    async def test_empty_list(self, client, mock_email_svc):
        """Candidate with no emails returns empty list."""
        mock_email_svc.list_emails.return_value = []
        response = await client.get("/v1/candidates/cnd_01TEST/emails")
        assert response.status_code == 200
        assert response.json()["data"] == []


class TestAddEmail:
    """Tests for POST /v1/candidates/{candidate_id}/emails."""

    async def test_add_returns_201(self, client, mock_email_svc):
        """Adding an email returns 201."""
        mock_email_svc.add_email.return_value = EMAIL_DATA
        response = await client.post(
            "/v1/candidates/cnd_01TEST/emails",
            json={"email": "alice@example.com"},
        )
        assert response.status_code == 201
        assert response.json()["data"]["public_id"] == "cem_01TEST"

    async def test_duplicate_email_returns_409(self, client, mock_email_svc):
        """Adding duplicate email returns 409 conflict."""
        mock_email_svc.add_email.side_effect = ConflictError(
            "Email already exists",
        )
        response = await client.post(
            "/v1/candidates/cnd_01TEST/emails",
            json={"email": "dup@example.com"},
        )
        assert response.status_code == 409

    async def test_invalid_email_returns_422(self, client):
        """Invalid email format returns 422."""
        response = await client.post(
            "/v1/candidates/cnd_01TEST/emails",
            json={"email": "not-valid"},
        )
        assert response.status_code == 422


class TestSetPrimary:
    """Tests for POST /v1/candidates/{id}/emails/{eid}/set-primary."""

    async def test_set_primary_returns_200(self, client, mock_email_svc):
        """Setting primary email returns 200."""
        primary = {**EMAIL_DATA, "is_primary": True}
        mock_email_svc.set_primary.return_value = primary
        response = await client.post(
            "/v1/candidates/cnd_01TEST/emails/cem_01TEST/set-primary",
        )
        assert response.status_code == 200
        assert response.json()["data"]["is_primary"] is True

    async def test_email_not_found(self, client, mock_email_svc):
        """Setting primary on missing email returns 404."""
        mock_email_svc.set_primary.side_effect = NotFoundError(
            "Email", "cem_NOPE",
        )
        response = await client.post(
            "/v1/candidates/cnd_01TEST/emails/cem_NOPE/set-primary",
        )
        assert response.status_code == 404


class TestMarkVerified:
    """Tests for POST /v1/candidates/{id}/emails/{eid}/verify."""

    async def test_verify_returns_200(self, client, mock_email_svc):
        """Marking email verified returns 200."""
        verified = {**EMAIL_DATA, "is_verified": True, "verified_at": NOW}
        mock_email_svc.mark_verified.return_value = verified
        response = await client.post(
            "/v1/candidates/cnd_01TEST/emails/cem_01TEST/verify",
        )
        assert response.status_code == 200
        assert response.json()["data"]["is_verified"] is True
