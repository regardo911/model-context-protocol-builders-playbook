# auth.py: only callers with a known token get in
import hmac
import os

from pydantic import AnyHttpUrl

from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings


class StaticTokenVerifier(TokenVerifier):
    """Accept the tokens listed in VALID_TOKENS (comma-separated)."""

    def __init__(self, tokens: list[str]):
        self.tokens = tokens

    async def verify_token(self, token: str) -> AccessToken | None:
        for number, known in enumerate(self.tokens, start=1):
            if hmac.compare_digest(token.encode(), known.encode()):
                return AccessToken(token=token, client_id=f"client-{number}", scopes=[])
        return None


def load_tokens() -> list[str]:
    return [t.strip() for t in os.environ.get("VALID_TOKENS", "").split(",") if t.strip()]


def auth_options(tokens: list[str], public_url: str) -> dict:
    """Arguments for MCPServer(...). The server only checks tokens. It does not hand them out."""
    return {
        "token_verifier": StaticTokenVerifier(tokens),
        "auth": AuthSettings(
            issuer_url=AnyHttpUrl(public_url),
            resource_server_url=AnyHttpUrl(f"{public_url}/mcp"),
            validate_token_resource=False,
        ),
    }
