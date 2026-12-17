"""Authentication architecture preparation for future JWT/OAuth2 + RBAC."""

from dataclasses import dataclass

from fastapi import Depends, HTTPException, status

from app.core.config import Settings, get_settings


@dataclass(frozen=True)
class AuthenticatedActor:
    """Represents the caller identity. Demo mode is explicitly unauthenticated."""

    actor_id: str
    role: str
    is_authenticated: bool


def require_actor(
    settings: Settings = Depends(get_settings),
) -> AuthenticatedActor:
    """
    Integration point for future JWT/OAuth2 authentication.

    - In `demo` mode (local hackathon only), returns an explicit unauthenticated actor.
    - In `jwt` mode, rejects requests until real token verification is configured.
    """
    if settings.auth_mode == "demo":
        return AuthenticatedActor(
            actor_id="demo-user",
            role="demo",
            is_authenticated=False,
        )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required. Configure JWT/OAuth2 verification.",
    )
