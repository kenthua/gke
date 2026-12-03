import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch


def _load_ate_mcp_server():
    """Import ate_mcp_server.py with httpx and mcp mocked."""
    if "httpx" not in sys.modules:
        httpx_mod = types.ModuleType("httpx")
        httpx_mod.ConnectError = ConnectionError
        httpx_mod.AsyncClient = MagicMock()
        sys.modules["httpx"] = httpx_mod

    mcp_mod = sys.modules.setdefault("mcp", types.ModuleType("mcp"))
    mcp_server_mod = sys.modules.setdefault("mcp.server", types.ModuleType("mcp.server"))
    mcp_mcpserver_mod = types.ModuleType("mcp.server.mcpserver")

    class FakeMCPServer:
        def __init__(self, name):
            self.name = name

        def tool(self):
            def decorator(fn):
                return fn
            return decorator

        def run(self):
            pass

    mcp_mcpserver_mod.MCPServer = FakeMCPServer
    mcp_mod.server = mcp_server_mod
    mcp_server_mod.mcpserver = mcp_mcpserver_mod
    sys.modules["mcp.server.mcpserver"] = mcp_mcpserver_mod

    sys.modules.pop("ate_mcp_server", None)
    tools_dir = os.path.dirname(os.path.abspath(__file__))
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)

    import ate_mcp_server
    return ate_mcp_server


class TestAteMcpServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load_ate_mcp_server()

    def test_is_port_open_true_and_false(self):
        with patch("socket.socket") as mock_socket:
            sock_instance = mock_socket.return_value.__enter__.return_value
            sock_instance.connect_ex.return_value = 0
            self.assertTrue(self.mod._is_port_open("127.0.0.1", 18443))

            sock_instance.connect_ex.return_value = 111
            self.assertFalse(self.mod._is_port_open("127.0.0.1", 18443))

    def test_suspend_sandbox_success_and_error(self):
        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout="suspended\n", stderr="")
            self.assertEqual(self.mod.suspend_sandbox("my-actor"), "suspended")

            mock_run.return_value = MagicMock(returncode=1, stdout="", stderr="not found\n")
            self.assertEqual(self.mod.suspend_sandbox("my-actor"), "Error: not found")

    def test_revert_sandbox_success_and_error(self):
        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout="reverted\n", stderr="")
            self.assertEqual(self.mod.revert_sandbox("my-actor"), "reverted")

            mock_run.return_value = MagicMock(returncode=1, stdout="", stderr="failed\n")
            self.assertEqual(self.mod.revert_sandbox("my-actor"), "Error: failed")

    def test_resume_sandbox_starts_proxy_when_port_closed(self):
        with (
            patch("subprocess.run") as mock_run,
            patch("subprocess.Popen") as mock_popen,
            patch.object(self.mod, "_is_port_open", return_value=False),
        ):
            mock_run.return_value = MagicMock(returncode=0, stdout="resumed\n", stderr="")
            res = self.mod.resume_sandbox("my-actor")
            self.assertEqual(res, "resumed")
            mock_popen.assert_called_once()


if __name__ == "__main__":
    unittest.main()
