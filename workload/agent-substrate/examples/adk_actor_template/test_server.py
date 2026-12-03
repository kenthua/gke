import io
import json
import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch


def _load_server_module():
    """Import server.py with ADK, uvicorn, and local HTTPServer mocked."""
    mock_app = MagicMock()

    # Provide lightweight stubs if optional packages are absent in minimal envs.
    if "pydantic" not in sys.modules:
        try:
            import pydantic  # noqa: F401
        except ImportError:
            pydantic_mod = types.ModuleType("pydantic")

            class BaseModel:
                def __init__(self, **kwargs):
                    for k, v in kwargs.items():
                        setattr(self, k, v)

            pydantic_mod.BaseModel = BaseModel
            sys.modules["pydantic"] = pydantic_mod

    if "uvicorn" not in sys.modules:
        uvicorn_mod = types.ModuleType("uvicorn")
        uvicorn_mod.run = MagicMock()
        sys.modules["uvicorn"] = uvicorn_mod

    google_mod = sys.modules.setdefault("google", types.ModuleType("google"))
    adk_mod = sys.modules.setdefault("google.adk", types.ModuleType("google.adk"))
    cli_mod = sys.modules.setdefault("google.adk.cli", types.ModuleType("google.adk.cli"))
    fast_api_mod = types.ModuleType("google.adk.cli.fast_api")
    fast_api_mod.get_fast_api_app = MagicMock(return_value=mock_app)
    google_mod.adk = adk_mod
    adk_mod.cli = cli_mod
    cli_mod.fast_api = fast_api_mod
    sys.modules["google.adk.cli.fast_api"] = fast_api_mod

    sys.modules.pop("server", None)
    server_dir = os.path.dirname(os.path.abspath(__file__))
    if server_dir not in sys.path:
        sys.path.insert(0, server_dir)

    with patch("http.server.HTTPServer") as mock_http_server:
        mock_http_server.return_value.serve_forever = MagicMock()
        import server

    return server, mock_app


class _FakeHandler:
    """Harness for testing server._MetadataHandler.do_GET without a real socket."""

    def __init__(self, handler_cls, path: str):
        self.handler = handler_cls.__new__(handler_cls)
        self.handler.path = path
        self.handler.wfile = io.BytesIO()
        self.status = None
        self.headers = {}

        def send_response(code):
            self.status = code

        def send_header(k, v):
            self.headers[k] = v

        def end_headers():
            pass

        self.handler.send_response = send_response
        self.handler.send_header = send_header
        self.handler.end_headers = end_headers
        self.handler.do_GET()

    @property
    def body(self) -> str:
        return self.handler.wfile.getvalue().decode("utf-8")


class TestAdkActorServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.mock_app = _load_server_module()

    def test_routes_registered(self):
        routes = [call.args for call in self.mock_app.add_api_route.call_args_list]
        self.assertIn(("/auth/token", self.server.set_access_token), routes)
        self.assertIn(("/healthz", self.server.wakeup_probe), routes)

    def test_wakeup_probe(self):
        resp = self.server.wakeup_probe()
        self.assertEqual(resp, {"status": "ready", "agent": "actor_resident_adk_agent"})

    def test_set_access_token_updates_state(self):
        payload = self.server.TokenPayload(access_token="ya29.test-token", expires_in=120)  # noqa: S106
        resp = self.server.set_access_token(payload)
        self.assertEqual(resp, {"status": "configured"})
        self.assertEqual(self.server._TOKEN_STATE["access_token"], "ya29.test-token")
        self.assertEqual(self.server._TOKEN_STATE["expires_in"], 120)

    def test_metadata_bridge_endpoints(self):
        self.server._TOKEN_STATE["access_token"] = "ya29.bridge-token"  # noqa: S105
        self.server._TOKEN_STATE["expires_in"] = 60

        token_res = _FakeHandler(
            self.server._MetadataHandler,
            "/computeMetadata/v1/instance/service-accounts/default/token",
        )
        self.assertEqual(token_res.status, 200)
        self.assertEqual(token_res.headers["Metadata-Flavor"], "Google")
        self.assertEqual(
            json.loads(token_res.body),
            {
                "access_token": "ya29.bridge-token",
                "expires_in": 60,
                "token_type": "Bearer",
            },
        )

        proj_res = _FakeHandler(
            self.server._MetadataHandler,
            "/computeMetadata/v1/project/project-id",
        )
        self.assertEqual(proj_res.status, 200)
        self.assertEqual(proj_res.body, self.server.PROJECT_ID)

        email_res = _FakeHandler(
            self.server._MetadataHandler,
            "/computeMetadata/v1/instance/service-accounts/default/email",
        )
        self.assertEqual(email_res.body, self.server.ACTOR_SA_EMAIL)

        sa_res = _FakeHandler(
            self.server._MetadataHandler,
            "/computeMetadata/v1/instance/service-accounts/default/",
        )
        sa_json = json.loads(sa_res.body)
        self.assertEqual(sa_json["aliases"], ["default"])

        fallback_res = _FakeHandler(self.server._MetadataHandler, "/computeMetadata/v1/")
        self.assertEqual(fallback_res.body, "ok")


if __name__ == "__main__":
    unittest.main()
