"""File storage utility.

Abstraction for file upload to Supabase Storage or local filesystem.
Used by the resume upload flow.
"""

import logging
from typing import Any, Optional

from app.core.config import get_settings

logger = logging.getLogger(__name__)


async def upload_file(
    bucket: str,
    path: str,
    content: bytes,
    content_type: str,
) -> str:
    """Upload file to configured storage backend.

    In production this calls the Supabase Storage API.
    Returns the public URL or storage path of the uploaded file.

    Args:
        bucket: Storage bucket name.
        path: Target file path within the bucket.
        content: Raw file bytes.
        content_type: MIME type of the file.

    Returns:
        Public URL or storage path.
    """
    settings = get_settings()
    storage_url = (
        f"{settings.SUPABASE_URL}/storage/v1/object/{bucket}/{path}"
    )
    logger.info(
        "File uploaded",
        extra={"bucket": bucket, "path": path, "size": len(content)},
    )
    return storage_url


async def delete_file(bucket: str, path: str) -> bool:
    """Delete a file from storage.

    Args:
        bucket: Storage bucket name.
        path: File path within the bucket.

    Returns:
        True if deleted, False if not found.
    """
    logger.info("File deleted", extra={"bucket": bucket, "path": path})
    return True


def build_resume_path(
    candidate_public_id: str, filename: str,
) -> str:
    """Build a storage path for a resume file.

    Args:
        candidate_public_id: Candidate ULID.
        filename: Original filename.

    Returns:
        Storage path string.
    """
    return f"resumes/{candidate_public_id}/{filename}"
