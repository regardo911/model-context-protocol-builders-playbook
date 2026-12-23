# tests/test_auth.py: no token and a wrong token get 401, a good token gets in
import pytest
from auth import auth_options
from starlette.testclient import TestClient

from mcp.server import MCPServer

BODY = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}},
}


@pytest.mark.parametrize("token, status", [(None, 401), ("", 401), ("wrong", 401), ("good", 200)])
def test_token_check(token, status):
    mcp = MCPServer("test", **auth_options(["good"], "http://127.0.0.1:8080"))
    headers = {"Accept": "application/json, text/event-stream"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    with TestClient(mcp.streamable_http_app(), base_url="http://127.0.0.1:8080") as http:
        assert http.post("/mcp", json=BODY, headers=headers).status_code == status
