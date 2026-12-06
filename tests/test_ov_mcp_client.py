#!/usr/bin/env python3
"""Tests for ov-mcp-client.py. Run from the repo root:

    python3 -m unittest discover -s tests -v

No server needed: these tests cover the JSON-RPC decoding, the endpoint
validation, the API-key loading, and the tool allowlist. Network calls are
never made.
"""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

CLIENT_PATH = Path(__file__).resolve().parent.parent / "ov-mcp-client.py"
_spec = importlib.util.spec_from_file_location("ov_mcp_client", CLIENT_PATH)
ov_mcp_client = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ov_mcp_client)


class DecodeTests(unittest.TestCase):
    def test_valid_result(self):
        payload = json.dumps({"jsonrpc": "2.0", "id": 3, "result": {"ok": True}}).encode()
        self.assertEqual(ov_mcp_client.Client.decode(payload, 3), {"ok": True})

    def test_wrong_request_id_returns_none(self):
        payload = json.dumps({"jsonrpc": "2.0", "id": 4, "result": {}}).encode()
        self.assertIsNone(ov_mcp_client.Client.decode(payload, 3))

    def test_error_response_raises(self):
        payload = json.dumps(
            {"jsonrpc": "2.0", "id": 3, "error": {"code": -32601, "message": "not found"}}
        ).encode()
        with self.assertRaises(ov_mcp_client.McpError):
            ov_mcp_client.Client.decode(payload, 3)

    def test_missing_jsonrpc_field_raises(self):
        with self.assertRaises(ov_mcp_client.McpError):
            ov_mcp_client.Client.decode(b'{"id": 3, "result": {}}', 3)


class EndpointTests(unittest.TestCase):
    def _client_with_endpoint(self, endpoint):
        with (
            mock.patch.object(ov_mcp_client, "ENDPOINT", endpoint),
            mock.patch.object(ov_mcp_client, "_api_key", return_value="aaa.bbb.ccc"),
        ):
            return ov_mcp_client.Client()

    def test_localhost_1933_accepted(self):
        client = self._client_with_endpoint("http://127.0.0.1:1933/mcp")
        self.assertEqual(client.host, "127.0.0.1")

    def test_https_rejected(self):
        with self.assertRaises(ov_mcp_client.McpError):
            self._client_with_endpoint("https://127.0.0.1:1933/mcp")

    def test_wrong_port_rejected(self):
        with self.assertRaises(ov_mcp_client.McpError):
            self._client_with_endpoint("http://127.0.0.1:9999/mcp")

    def test_query_string_rejected(self):
        with self.assertRaises(ov_mcp_client.McpError):
            self._client_with_endpoint("http://127.0.0.1:1933/mcp?x=1")


class ApiKeyTests(unittest.TestCase):
    def _config_with(self, tmp, content):
        cfg = Path(tmp) / ".openviking" / "ovcli.conf"
        cfg.parent.mkdir(parents=True)
        cfg.write_text(content)
        return cfg

    def test_missing_config_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / ".openviking" / "ovcli.conf"
            with mock.patch.object(ov_mcp_client, "CONFIG", cfg):
                with self.assertRaises(ov_mcp_client.McpError):
                    ov_mcp_client._api_key()

    def test_bad_key_format_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = self._config_with(tmp, json.dumps({"api_key": "not-a-key"}))
            with mock.patch.object(ov_mcp_client, "CONFIG", cfg):
                with self.assertRaises(ov_mcp_client.McpError):
                    ov_mcp_client._api_key()

    def test_good_key_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = self._config_with(tmp, json.dumps({"api_key": "aaa.bbb.ccc"}))
            with mock.patch.object(ov_mcp_client, "CONFIG", cfg):
                self.assertEqual(ov_mcp_client._api_key(), "aaa.bbb.ccc")


class AllowlistTests(unittest.TestCase):
    def test_expected_tools_allowed(self):
        for name in ("health", "search", "find", "remember", "read", "write", "edit", "list", "tree"):
            self.assertIn(name, ov_mcp_client.ALLOWED_TOOLS)

    def test_unknown_tool_not_allowed(self):
        self.assertNotIn("delete-all", ov_mcp_client.ALLOWED_TOOLS)


if __name__ == "__main__":
    unittest.main()
