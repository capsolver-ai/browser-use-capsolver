"""Verify a real stdio connection without sending a provider request."""
import os
from pathlib import Path
import sys
import unittest

SERVER = os.environ.get("CAPSOLVER_MCP_PYTHON")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))


@unittest.skipUnless(SERVER, "Set CAPSOLVER_MCP_PYTHON to run the stdio integration check")
class MCPProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_registered_tools_over_stdio(self):
        from unittest.mock import patch
        from label_flow import session_for

        # Tool discovery only. No requests are made to the provider.
        with patch.dict(os.environ, {"CAPSOLVER_API_KEY": "unused-for-tool-discovery"}):
            async with session_for(SERVER) as session:
                names = {tool.name for tool in (await session.list_tools()).tools}
                self.assertTrue({"create_task", "wait_for_result", "get_account_balance"} <= names)
