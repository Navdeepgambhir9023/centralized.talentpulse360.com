"""Candidate Emails endpoint.

Handles HTTP concerns for candidate email operations.
Route prefix: /v1/candidates/{candidate_id}/emails
"""

from fastapi import APIRouter, Depends, status
from tp360_shared.models.responses import DataResponse, ListResponse

from app.api.deps import get_candidate_email_service
from app.models.candidate_email import AddEmailRequest, CandidateEmailResponse
from app.services.candidate_email_service import CandidateEmailService

router = APIRouter(
    prefix="/candidates/{candidate_id}/emails",
    tags=["candidate-emails"],
)


@router.get(
    "",
    response_model=ListResponse,
    summary="List candidate emails",
)
async def list_emails(
    candidate_id: str,
    service: CandidateEmailService = Depends(get_candidate_email_service),
) -> ListResponse:
    """List all email addresses for a candidate.

    Args:
        candidate_id: Candidate ULID public identifier.
        service: Injected CandidateEmailService.

    Returns:
        ListResponse wrapping email records.
    """
    emails = await service.list_emails(candidate_id)
    items = [CandidateEmailResponse(**e).model_dump() for e in emails]
    return ListResponse(data=items, meta={"total": len(items)})


@router.post(
    "",
    response_model=DataResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add email to candidate",
)
async def add_email(
    candidate_id: str,
    body: AddEmailRequest,
    service: CandidateEmailService = Depends(get_candidate_email_service),
) -> DataResponse:
    """Add a new email address to a candidate.

    Args:
        candidate_id: Candidate ULID public identifier.
        body: Email creation data.
        service: Injected CandidateEmailService.

    Returns:
        DataResponse wrapping the created email record.
    """
    email_record = await service.add_email(
        candidate_id, body.model_dump(),
    )
    return DataResponse(
        data=CandidateEmailResponse(**email_record).model_dump(),
    )


@router.post(
    "/{email_id}/set-primary",
    response_model=DataResponse,
    summary="Set email as primary",
)
async def set_primary(
    candidate_id: str,
    email_id: str,
    service: CandidateEmailService = Depends(get_candidate_email_service),
) -> DataResponse:
    """Set an email as the primary for a candidate.

    Args:
        candidate_id: Candidate ULID public identifier.
        email_id: Email record ULID public identifier.
        service: Injected CandidateEmailService.

    Returns:
        DataResponse wrapping the updated email record.
    """
    updated = await service.set_primary(candidate_id, email_id)
    return DataResponse(
        data=CandidateEmailResponse(**updated).model_dump(),
    )


@router.post(
    "/{email_id}/verify",
    response_model=DataResponse,
    summary="Mark email as verified",
)
async def mark_verified(
    candidate_id: str,
    email_id: str,
    service: CandidateEmailService = Depends(get_candidate_email_service),
) -> DataResponse:
    """Mark an email as verified.

    Args:
        candidate_id: Candidate ULID public identifier.
        email_id: Email record ULID public identifier.
        service: Injected CandidateEmailService.

    Returns:
        DataResponse wrapping the updated email record.
    """
    updated = await service.mark_verified(candidate_id, email_id)
    return DataResponse(
        data=CandidateEmailResponse(**updated).model_dump(),
    )
