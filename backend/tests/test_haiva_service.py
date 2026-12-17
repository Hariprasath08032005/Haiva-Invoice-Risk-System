"""Unit tests for HaivaIntegrationService and Haiva FastAPI endpoints using mocked HTTP."""

import json
import unittest

import httpx
from fastapi.testclient import TestClient

from app.api.v1.endpoints.haiva import get_haiva_service
from app.core.config import Settings, get_settings
from app.core.rate_limit import haiva_rate_limiter
from app.main import app
from app.services.haiva_service import (
    HaivaIntegrationService,
    HaivaNotConfiguredError,
    HaivaServiceError,
)


class TestHaivaIntegrationService(unittest.TestCase):
    """Test Haiva service configuration, session, chat, and error handling."""

    def test_missing_configuration_raises_error(self):
        settings = Settings(
            _env_file=None,
            haiva_api_base_url=None,
            haiva_api_key=None,
            haiva_p_key=None,
        )
        service = HaivaIntegrationService(settings=settings)
        self.assertFalse(service.is_configured())
        with self.assertRaises(HaivaNotConfiguredError):
            service.create_session(agent_id="agent-123")

    def test_status_never_exposes_secrets(self):
        settings = Settings(
            _env_file=None,
            haiva_api_base_url="https://example.invalid",
            haiva_api_key="secret-api-key",
            haiva_p_key="secret-p-key",
            haiva_invoice_agent_id="agent-inv",
        )
        service = HaivaIntegrationService(settings=settings)
        status = service.get_integration_status()
        self.assertTrue(status["configured"])
        self.assertNotIn("secret-api-key", str(status))
        self.assertNotIn("secret-p-key", str(status))

    def test_create_session_and_send_message_mocked(self):
        def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(request.headers.get("apikey"), "test-api-key")
            self.assertEqual(request.headers.get("pkey"), "test-p-key")
            if request.url.path.endswith("/v1/session"):
                self.assertEqual(request.url.params.get("agent_id"), "agent-coord")
                self.assertNotIn("agentId", request.url.params)
                return httpx.Response(
                    200, json={"sessionId": "sess-001", "userId": "user-001"}
                )
            if request.url.path.endswith("/v1/chat"):
                self.assertEqual(request.url.params.get("agentId"), "agent-coord")
                body = json.loads(request.content.decode("utf-8"))
                self.assertEqual(body["sessionId"], "sess-001")
                self.assertEqual(body["contentType"], "Json")
                self.assertEqual(body["chatByType"], "user")
                self.assertEqual(body["content"]["type"], "text")
                self.assertEqual(body["content"]["data"]["message"], "Hello")
                return httpx.Response(
                    200,
                    json={
                        "sessionId": "sess-001",
                        "userId": "user-001",
                        "agentId": "agent-coord",
                        "response": "OK",
                        "statusCode": 200,
                    },
                )
            return httpx.Response(404)

        client = httpx.Client(transport=httpx.MockTransport(handler))
        settings = Settings(
            _env_file=None,
            haiva_api_base_url="https://haiva.local",
            haiva_session_endpoint="/v1/session",
            haiva_chat_endpoint="/v1/chat",
            haiva_api_key="test-api-key",
            haiva_p_key="test-p-key",
            haiva_coordinator_agent_id="agent-coord",
        )
        service = HaivaIntegrationService(settings=settings, http_client=client)

        sess = service.create_session(agent_id="agent-coord")
        self.assertEqual(sess["sessionId"], "sess-001")

        msg = service.send_message(session_id="sess-001", message="Hello")
        self.assertEqual(msg["response"], "OK")

    def test_http_error_raises_haiva_service_error(self):
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(502, json={"error": "Bad Gateway"})

        client = httpx.Client(transport=httpx.MockTransport(handler))
        settings = Settings(
            _env_file=None,
            haiva_api_base_url="https://haiva.local",
            haiva_session_endpoint="/v1/session",
            haiva_api_key="test-api-key",
            haiva_p_key="test-p-key",
        )
        service = HaivaIntegrationService(settings=settings, http_client=client)

        with self.assertRaises(HaivaServiceError):
            service.create_session(agent_id="agent-inv")


class TestHaivaEndpoints(unittest.TestCase):
    """Test Haiva FastAPI endpoints with mocked service."""

    def setUp(self):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.path.endswith("/v1/session"):
                return httpx.Response(
                    200, json={"sessionId": "sess-api-1", "userId": "usr-1"}
                )
            if request.url.path.endswith("/v1/chat"):
                return httpx.Response(
                    200,
                    json={
                        "sessionId": "sess-api-1",
                        "chatBy": "coord-1",
                        "chatByType": "agent",
                        "content": {
                            "type": "text",
                            "data": {
                                "message": "Welcome to the Risk Verification System.",
                                "status": "success",
                            },
                        },
                        "timestamp": 1797500507,
                        "statusCode": "200",
                    },
                )
            return httpx.Response(404)

        client = httpx.Client(transport=httpx.MockTransport(handler))
        settings = Settings(
            _env_file=None,
            haiva_api_base_url="https://haiva.local",
            haiva_session_endpoint="/v1/session",
            haiva_chat_endpoint="/v1/chat",
            haiva_api_key="k1",
            haiva_p_key="k2",
            haiva_coordinator_agent_id="coord-1",
        )
        self.mock_service = HaivaIntegrationService(
            settings=settings, http_client=client
        )
        app.dependency_overrides[get_haiva_service] = lambda: self.mock_service
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_haiva_status_session_and_chat_endpoints(self):
        st = self.client.get("/api/v1/haiva/status")
        self.assertEqual(st.status_code, 200)
        self.assertTrue(st.json()["configured"])

        sess = self.client.post(
            "/api/v1/haiva/sessions", json={"agent_type": "coordinator"}
        )
        self.assertEqual(sess.status_code, 200)
        self.assertEqual(sess.json()["sessionId"], "sess-api-1")

        chat = self.client.post(
            "/api/v1/haiva/chat",
            json={"session_id": "sess-api-1", "message": "Ping"},
        )
        self.assertEqual(chat.status_code, 200)
        self.assertEqual(
            chat.json()["response"], "Welcome to the Risk Verification System."
        )
        self.assertEqual(chat.json()["agentId"], "coord-1")
        self.assertEqual(chat.json()["timestamp"], 1797500507)
        self.assertEqual(chat.json()["statusCode"], 200)
        self.assertEqual(chat.json()["raw"], {})

    def test_production_disallows_demo_auth_mode(self):
        with self.assertRaises(ValueError):
            Settings(_env_file=None, app_env="production", auth_mode="demo")

    def test_haiva_rate_limit_enforced(self):
        haiva_rate_limiter.reset()
        limited_settings = Settings(
            _env_file=None,
            haiva_rate_limit_requests=2,
            haiva_rate_limit_window_seconds=60,
        )
        app.dependency_overrides[get_settings] = lambda: limited_settings
        try:
            r1 = self.client.post(
                "/api/v1/haiva/sessions", json={"agent_type": "coordinator"}
            )
            r2 = self.client.post(
                "/api/v1/haiva/sessions", json={"agent_type": "coordinator"}
            )
            r3 = self.client.post(
                "/api/v1/haiva/sessions", json={"agent_type": "coordinator"}
            )
            self.assertEqual(r1.status_code, 200)
            self.assertEqual(r2.status_code, 200)
            self.assertEqual(r3.status_code, 429)
        finally:
            haiva_rate_limiter.reset()


if __name__ == "__main__":
    unittest.main()
