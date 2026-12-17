"""Pydantic schemas for Haiva session and chat endpoints."""

from typing import Any, Dict, Literal, Optional, Union

from pydantic import BaseModel, Field


class HaivaStatusResponse(BaseModel):
    """Safe Haiva integration readiness status."""

    configured: bool
    has_base_url: bool
    has_api_key: bool
    has_p_key: bool
    agents_configured: Dict[str, bool]


class HaivaSessionCreateRequest(BaseModel):
    """Request to create a Haiva conversation session."""

    agent_type: Literal["coordinator", "invoice", "supplier"] = "coordinator"


class HaivaSessionResponse(BaseModel):
    """Response from Haiva session creation."""

    sessionId: Optional[str] = None
    userId: Optional[str] = None
    agentId: Optional[str] = None
    statusCode: Optional[int] = None
    raw: Dict[str, Any] = Field(default_factory=dict)


class HaivaChatRequest(BaseModel):
    """Request to send a message to an active Haiva session."""

    session_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1, max_length=4000)
    user_id: str = Field(default="finance-reviewer", min_length=1)
    agent_type: Literal["coordinator", "invoice", "supplier"] = "coordinator"


class HaivaChatResponse(BaseModel):
    """Response from Haiva chat endpoint."""

    response: Optional[Any] = None
    agentId: Optional[str] = None
    sessionId: Optional[str] = None
    userId: Optional[str] = None
    timestamp: Optional[Union[int, float, str]] = None
    statusCode: Optional[int] = None
    raw: Dict[str, Any] = Field(default_factory=dict)
