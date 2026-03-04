"""Identity-service-specific exceptions.

Extends the tp360_shared exception hierarchy with domain-specific errors.
These exceptions are raised by the service layer, never by endpoints.
"""

from tp360_shared.errors.exceptions import AppError


class CandidateDuplicateError(AppError):
    """Candidate with matching email already exists."""

    def __init__(self, email: str, existing_public_id: str) -> None:
        super().__init__(
            code="CANDIDATE_DUPLICATE",
            message=f"Candidate with email '{email}' already exists",
            status_code=409,
            details={"existing_public_id": existing_public_id},
        )


class ResumeSizeLimitError(AppError):
    """Uploaded resume exceeds maximum allowed file size."""

    def __init__(self, file_size_mb: float, max_size_mb: int) -> None:
        super().__init__(
            code="RESUME_SIZE_LIMIT",
            message=f"Resume size {file_size_mb:.1f}MB exceeds limit of {max_size_mb}MB",
            status_code=400,
        )


class ResumeTypeNotAllowedError(AppError):
    """Uploaded resume has a disallowed file type."""

    def __init__(self, file_type: str, allowed_types: list[str]) -> None:
        super().__init__(
            code="RESUME_TYPE_NOT_ALLOWED",
            message=f"File type '{file_type}' is not allowed",
            status_code=400,
            details={"allowed_types": allowed_types},
        )


class InvalidStatusTransitionError(AppError):
    """Resume status transition is not valid."""

    def __init__(self, current_status: str, target_status: str) -> None:
        super().__init__(
            code="INVALID_STATUS_TRANSITION",
            message=f"Cannot transition from '{current_status}' to '{target_status}'",
            status_code=409,
        )


class CandidateMergeError(AppError):
    """Error during candidate merge operation."""

    def __init__(self, message: str) -> None:
        super().__init__(
            code="CANDIDATE_MERGE_ERROR",
            message=message,
            status_code=409,
        )
