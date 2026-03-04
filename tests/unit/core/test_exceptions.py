"""Tests for app.core.exceptions — identity-service custom exceptions."""

import pytest

from app.core.exceptions import (
    CandidateDuplicateError,
    CandidateMergeError,
    InvalidStatusTransitionError,
    ResumeSizeLimitError,
    ResumeTypeNotAllowedError,
)
from tp360_shared.errors.exceptions import AppError


class TestCandidateDuplicateError:
    def test_attributes(self):
        err = CandidateDuplicateError("a@b.com", "cnd_01X")
        assert err.status_code == 409
        assert err.code == "CANDIDATE_DUPLICATE"
        assert "a@b.com" in err.message
        assert err.details["existing_public_id"] == "cnd_01X"

    def test_inherits_app_error(self):
        assert issubclass(CandidateDuplicateError, AppError)


class TestResumeSizeLimitError:
    def test_attributes(self):
        err = ResumeSizeLimitError(15.5, 10)
        assert err.status_code == 400
        assert err.code == "RESUME_SIZE_LIMIT"
        assert "15.5" in err.message


class TestResumeTypeNotAllowedError:
    def test_attributes(self):
        err = ResumeTypeNotAllowedError("exe", ["pdf", "docx"])
        assert err.status_code == 400
        assert err.code == "RESUME_TYPE_NOT_ALLOWED"
        assert err.details["allowed_types"] == ["pdf", "docx"]


class TestInvalidStatusTransitionError:
    def test_attributes(self):
        err = InvalidStatusTransitionError("pending", "analyzed")
        assert err.status_code == 409
        assert err.code == "INVALID_STATUS_TRANSITION"
        assert "pending" in err.message
        assert "analyzed" in err.message


class TestCandidateMergeError:
    def test_attributes(self):
        err = CandidateMergeError("Cannot merge self")
        assert err.status_code == 409
        assert err.code == "CANDIDATE_MERGE_ERROR"
        assert err.message == "Cannot merge self"
