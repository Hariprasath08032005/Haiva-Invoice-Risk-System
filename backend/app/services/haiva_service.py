"""
Placeholder service for Haiva Enterprise AI platform integration.

IMPORTANT:
Do NOT invent Haiva API URLs, tokens, or authentication methods.
Actual integration will be implemented only after confirming:
1. Haiva workspace API base URL / endpoint(s)
2. Authentication method (e.g., API key header, OAuth2, bearer token)
3. Request payload schema for triggering:
   - Invoice Verification Agent
   - Supplier Risk Verification Agent
   - Risk Investigation Coordinator
4. Response payload schema (synchronous or asynchronous job/polling)
"""

from typing import Any, Dict


class HaivaIntegrationService:
    """Placeholder client for Haiva agent orchestration."""

    def __init__(self) -> None:
        # Configuration will be loaded from environment variables in a later phase.
        self.is_configured = False

    def get_integration_status(self) -> Dict[str, Any]:
        """Return current integration readiness status."""
        return {
            "configured": self.is_configured,
            "required_details": [
                "Haiva API endpoint URL",
                "Authentication method and credentials (via environment variables)",
                "Agent invocation request/response contract",
            ],
        }
