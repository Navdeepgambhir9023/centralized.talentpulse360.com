"""Identity service configuration.

Extends BaseServiceSettings with identity-service-specific settings.
All configuration loaded from environment variables.
"""

from functools import lru_cache

from tp360_shared.config.base_settings import BaseServiceSettings


class Settings(BaseServiceSettings):
    """Identity service configuration.

    Inherits common settings and adds identity-specific fields.
    """

    SERVICE_NAME: str = "identity-service"
    SERVICE_PORT: int = 8004

    # File storage
    SUPABASE_STORAGE_BUCKET: str = "resumes"
    MAX_RESUME_SIZE_MB: int = 10
    ALLOWED_RESUME_TYPES: list[str] = ["pdf", "docx", "doc", "txt"]

    # Deduplication
    DEDUP_EMAIL_EXACT_MATCH: bool = True
    DEDUP_FUZZY_NAME_THRESHOLD: float = 0.85

    # Search index
    SEARCH_INDEX_BATCH_SIZE: int = 100


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings instance.

    Returns:
        Application settings loaded from environment.
    """
    return Settings()
