"""Exception-to-HTTP mapping for identity service.

Registers identity-specific exception handlers on the FastAPI app.
Uses tp360_shared global handlers plus any service-specific overrides.
"""

from fastapi import FastAPI

from tp360_shared.errors.handlers import register_exception_handlers


def setup_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the app.

    Args:
        app: The FastAPI application instance.
    """
    register_exception_handlers(app)
