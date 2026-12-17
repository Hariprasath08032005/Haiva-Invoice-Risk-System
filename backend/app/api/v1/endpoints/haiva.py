"""Haiva Enterprise AI session and chat REST endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.auth import AuthenticatedActor, require_actor
from app.core.config import Settings, get_settings
from app.core.rate_limit import enforce_haiva_rate_limit

from app.schemas.haiva import (
    HaivaChatRequest,
    HaivaChatResponse,
    HaivaSessionCreateRequest,
    HaivaSessionResponse,
    HaivaStatusResponse,
)
from app.services.haiva_service import (
    HaivaIntegrationService,
    HaivaNotConfiguredError,
    HaivaServiceError,
)

router = APIRouter()


def get_haiva_service() -> HaivaIntegrationService:
    """Dependency provider for HaivaIntegrationService."""
    return HaivaIntegrationService()


@router.get(
    "/status",
    response_model=HaivaStatusResponse,
    summary="Get Haiva integration status",
    description="Check whether Haiva configuration and agent IDs are loaded (no secrets exposed).",
)
def get_haiva_status(service: HaivaIntegrationService = Depends(get_haiva_service)):
    return service.get_integration_status()


@router.post(
    "/sessions",
    response_model=HaivaSessionResponse,
    summary="Create Haiva session",
    description="Create a conversation session for coordinator, invoice, or supplier agent.",
)
def create_haiva_session(
    payload: HaivaSessionCreateRequest,
    service: HaivaIntegrationService = Depends(get_haiva_service),
    settings: Settings = Depends(get_settings),
    _actor: AuthenticatedActor = Depends(require_actor),
    _rate_limit: None = Depends(enforce_haiva_rate_limit),
):
    try:
        agent_id = service.resolve_agent_id(payload.agent_type)
        data = service.create_session(agent_id=agent_id)
        return HaivaSessionResponse(
            sessionId=data.get("sessionId"),
            userId=data.get("userId"),
            agentId=data.get("agentId") or agent_id,
            statusCode=data.get("statusCode", 200),
            raw=data if settings.haiva_include_raw_response else {},
        )
    except HaivaNotConfiguredError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except HaivaServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc


@router.post(
    "/chat",
    response_model=HaivaChatResponse,
    summary="Send message to Haiva agent",
    description="Send a message to an active Haiva conversation session.",
)
def send_haiva_chat(
    payload: HaivaChatRequest,
    service: HaivaIntegrationService = Depends(get_haiva_service),
    settings: Settings = Depends(get_settings),
    _actor: AuthenticatedActor = Depends(require_actor),
    _rate_limit: None = Depends(enforce_haiva_rate_limit),
):
    try:
        agent_id = service.resolve_agent_id(payload.agent_type)
        data = service.send_message(
            session_id=payload.session_id,
            message=payload.message,
            user_id=payload.user_id,
            agent_id=agent_id,
        )
        content_obj = data.get("content") if isinstance(data.get("content"), dict) else {}
        content_data = (
            content_obj.get("data") if isinstance(content_obj.get("data"), dict) else {}
        )
        extracted_message = content_data.get("message") or data.get("response")
        extracted_agent_id = data.get("chatBy") or data.get("agentId")
        raw_status = data.get("statusCode", 200)
        try:
            parsed_status = int(raw_status)
        except (TypeError, ValueError):
            parsed_status = 200

        return HaivaChatResponse(
            response=extracted_message,
            agentId=extracted_agent_id,
            sessionId=data.get("sessionId") or payload.session_id,
            userId=data.get("userId") or payload.user_id,
            timestamp=data.get("timestamp"),
            statusCode=parsed_status,
            raw=data if settings.haiva_include_raw_response else {},
        )
    except HaivaNotConfiguredError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except HaivaServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
