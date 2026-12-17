"""
Haiva Enterprise AI platform integration service.

Verified contract:
- Session: POST /v1/session (headers: apikey, pkey, Content-Type: application/json)
- Chat: POST /v1/chat with content.data.message, content.type, contentType,
  chatByType, chatBy, and sessionId.
"""

import logging
from typing import Any, Dict, Literal, Optional

import httpx

from app.core.config import Settings, get_settings

logger = logging.getLogger(__name__)

AgentRole = Literal["coordinator", "invoice", "supplier"]


class HaivaNotConfiguredError(RuntimeError):
    """Raised when required Haiva URL, credentials, or agent IDs are missing."""


class HaivaServiceError(RuntimeError):
    """Raised when a Haiva API request fails or returns an invalid response."""


class HaivaIntegrationService:
    """Client for Haiva session creation and agent messaging."""

    def __init__(
        self,
        settings: Optional[Settings] = None,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._http_client = http_client

    def is_configured(self) -> bool:
        """Return True only when base URL and both Haiva keys are present."""
        return bool(
            self._settings.haiva_api_base_url
            and self._settings.haiva_api_key
            and self._settings.haiva_p_key
        )

    def resolve_agent_id(self, agent_type: AgentRole) -> str:
        """Resolve configured agent ID for coordinator, invoice, or supplier."""
        mapping = {
            "coordinator": self._settings.haiva_coordinator_agent_id,
            "invoice": self._settings.haiva_invoice_agent_id,
            "supplier": self._settings.haiva_supplier_agent_id,
        }
        agent_id = mapping.get(agent_type)
        if not agent_id:
            raise HaivaNotConfiguredError(
                f"Haiva agent ID for '{agent_type}' is not configured."
            )
        return agent_id

    def get_integration_status(self) -> Dict[str, Any]:
        """Return safe integration readiness status without exposing secrets."""
        return {
            "configured": self.is_configured(),
            "has_base_url": bool(self._settings.haiva_api_base_url),
            "has_api_key": bool(self._settings.haiva_api_key),
            "has_p_key": bool(self._settings.haiva_p_key),
            "agents_configured": {
                "coordinator": bool(self._settings.haiva_coordinator_agent_id),
                "invoice": bool(self._settings.haiva_invoice_agent_id),
                "supplier": bool(self._settings.haiva_supplier_agent_id),
            },
        }

    def _build_headers(self) -> Dict[str, str]:
        if not self._settings.haiva_api_key or not self._settings.haiva_p_key:
            raise HaivaNotConfiguredError(
                "Haiva API credentials (HAIVA_API_KEY, HAIVA_P_KEY) are not configured."
            )
        return {
            "Content-Type": "application/json",
            "apikey": self._settings.haiva_api_key,
            "pkey": self._settings.haiva_p_key,
        }

    def _require_base_url(self) -> str:
        if not self._settings.haiva_api_base_url:
            raise HaivaNotConfiguredError("HAIVA_API_BASE_URL is not configured.")
        return self._settings.haiva_api_base_url.rstrip("/")

    def create_session(
        self, agent_id: str, session_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a conversation session for a given Haiva agent."""
        if not agent_id:
            raise HaivaNotConfiguredError("Agent ID is required to create a session.")

        base_url = self._require_base_url()
        endpoint = session_path or self._settings.haiva_session_endpoint
        url = f"{base_url}/{endpoint.lstrip('/')}"
        headers = self._build_headers()
        params: Dict[str, str] = {"agent_id": agent_id}
        optional_params = {
            "agent_version": self._settings.haiva_agent_version,
            "agent_platform": self._settings.haiva_agent_platform,
            "environment": self._settings.haiva_environment,
            "org_id": self._settings.haiva_org_id,
            "workspace_id": self._settings.haiva_workspace_id,
        }
        for key, value in optional_params.items():
            if value:
                params[key] = value

        try:
            if self._http_client is not None:
                response = self._http_client.post(
                    url, params=params, json={}, headers=headers, timeout=30.0
                )
            else:
                with httpx.Client(timeout=30.0) as client:
                    response = client.post(url, params=params, json={}, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException as exc:
            raise HaivaServiceError("Haiva session request timed out.") from exc
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "Haiva session error: POST %s params=%s status=%s",
                endpoint,
                list(params.keys()),
                exc.response.status_code,
            )
            raise HaivaServiceError(
                f"Haiva session request failed with HTTP {exc.response.status_code}."
            ) from exc
        except (httpx.RequestError, ValueError) as exc:
            raise HaivaServiceError(
                "Invalid response or connection error from Haiva."
            ) from exc

    def send_message(
        self,
        session_id: str,
        message: str,
        user_id: str = "finance-reviewer",
        agent_id: Optional[str] = None,
        chat_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send a message to a Haiva agent within an existing session."""
        if not session_id or not message:
            raise HaivaNotConfiguredError(
                "Both session_id and message are required."
            )

        resolved_agent_id = agent_id or self.resolve_agent_id("coordinator")
        base_url = self._require_base_url()
        endpoint = chat_path or self._settings.haiva_chat_endpoint
        url = f"{base_url}/{endpoint.lstrip('/')}"
        headers = self._build_headers()

        params: Dict[str, str] = {"agentId": resolved_agent_id}
        optional_params = {
            "agent_version": self._settings.haiva_agent_version,
            "agent_platform": self._settings.haiva_agent_platform,
            "environment": self._settings.haiva_environment,
            "org_id": self._settings.haiva_org_id,
            "workspace_id": self._settings.haiva_workspace_id,
        }
        for key, value in optional_params.items():
            if value:
                params[key] = value

        payload = {
            "content": {
                "data": {"message": message},
                "type": "text",
            },
            "contentType": "Json",
            "chatByType": "user",
            "chatBy": user_id,
            "sessionId": session_id,
        }

        try:
            if self._http_client is not None:
                response = self._http_client.post(
                    url, params=params, json=payload, headers=headers, timeout=60.0
                )
            else:
                with httpx.Client(timeout=60.0) as client:
                    response = client.post(
                        url, params=params, json=payload, headers=headers
                    )
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException as exc:
            raise HaivaServiceError("Haiva chat request timed out.") from exc
        except httpx.HTTPStatusError as exc:
            raise HaivaServiceError(
                f"Haiva chat request failed with HTTP {exc.response.status_code}."
            ) from exc
        except (httpx.RequestError, ValueError) as exc:
            raise HaivaServiceError(
                "Invalid response or connection error from Haiva."
            ) from exc
