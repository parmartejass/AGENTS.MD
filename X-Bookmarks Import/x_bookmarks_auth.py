from __future__ import annotations

import base64
import hashlib
import json
import logging
import secrets
import time
import webbrowser
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from x_runtime import atomic_write_text, request_json, summarize_payload


logger = logging.getLogger(__name__)
TOKEN_URL = "https://api.twitter.com/2/oauth2/token"


@dataclass(frozen=True)
class AuthConfig:
    client_id: str
    client_secret: str
    redirect_uri: str
    scopes: str
    token_file: Path
    auth_timeout_seconds: int = 300
    oauth_server_timeout_seconds: int = 10


class _Handler(BaseHTTPRequestHandler):
    code: str | None = None
    error_message: str | None = None
    expected_state: str | None = None

    def do_GET(self) -> None:  # noqa: N802
        query = {key: values[0] for key, values in parse_qs(urlparse(self.path).query).items()}
        if query.get("error"):
            _Handler.error_message = query.get("error_description") or query["error"]
            logger.warning("OAuth callback returned error: %s", _Handler.error_message)
            return self._write_html(400, f"<h2>Error: {_Handler.error_message}</h2>")
        if query.get("state") != _Handler.expected_state:
            _Handler.error_message = "OAuth callback state mismatch."
            logger.warning("Rejected OAuth callback because state validation failed.")
            return self._write_html(400, "<h2>Error: invalid state</h2>")
        if not query.get("code"):
            _Handler.error_message = "OAuth callback did not include an authorization code."
            logger.warning("Rejected OAuth callback because code was missing.")
            return self._write_html(400, "<h2>Error: missing code</h2>")
        _Handler.code = query["code"]
        self._write_html(200, "<h2>Done! You can close this tab.</h2>")

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        logger.debug("OAuth callback server: " + format, *args)

    def _write_html(self, status_code: int, payload: str) -> None:
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(payload.encode("utf-8"))


def get_access_token(config: AuthConfig) -> str:
    if config.token_file.exists():
        token_data = json.loads(config.token_file.read_text(encoding="utf-8"))
        if time.time() < token_data.get("obtained_at", 0) + token_data.get("expires_in", 7200) - 60:
            return token_data["access_token"]
        if "refresh_token" in token_data:
            logger.info("Token expired, refreshing...")
            refreshed = _token_request(config, {"grant_type": "refresh_token",
                                                "refresh_token": token_data["refresh_token"]})
            if refreshed:
                return refreshed["access_token"]
    return _do_pkce_auth(config)["access_token"]


def _do_pkce_auth(config: AuthConfig) -> dict:
    verifier = secrets.token_urlsafe(64)[:128]
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(32)
    _Handler.code = _Handler.error_message = None
    _Handler.expected_state = state
    auth_url = "https://twitter.com/i/oauth2/authorize?" + urlencode({
        "response_type": "code", "client_id": config.client_id, "redirect_uri": config.redirect_uri,
        "scope": config.scopes, "state": state, "code_challenge": challenge, "code_challenge_method": "S256",
    })
    server = HTTPServer(("127.0.0.1", 8765), _Handler)
    server.timeout = config.oauth_server_timeout_seconds
    try:
        logger.info("Opening browser for X authorization...")
        logger.info("If the browser does not open, visit:\n%s\n", auth_url)
        webbrowser.open(auth_url)
        logger.info("Waiting for authorization (timeout: 5 minutes)...")
        deadline = time.time() + config.auth_timeout_seconds
        while _Handler.code is None and _Handler.error_message is None and time.time() < deadline:
            server.handle_request()
    finally:
        server.server_close()
    if _Handler.error_message:
        raise RuntimeError(f"Authorization failed: {_Handler.error_message}")
    if _Handler.code is None:
        raise RuntimeError("Authorization timed out after 5 minutes.")
    logger.info("Exchanging code for token...")
    return _token_request(config, {"code": _Handler.code, "grant_type": "authorization_code",
                                   "redirect_uri": config.redirect_uri, "code_verifier": verifier})


def _token_request(config: AuthConfig, form: dict[str, str]) -> dict | None:
    """Exchange a code (must succeed) or refresh a token (may fail), persisting the new token."""

    refreshing = form["grant_type"] == "refresh_token"
    credentials = base64.b64encode(f"{config.client_id}:{config.client_secret}".encode()).decode()
    response = request_json("POST", TOKEN_URL, headers={"Authorization": f"Basic {credentials}"},
                            form_data={**form, "client_id": config.client_id}, context=f"POST {TOKEN_URL}")
    if response.status != 200:
        if not refreshing:
            raise RuntimeError(f"Token exchange failed ({response.status}): {summarize_payload(response.data)}")
        logger.warning("Token refresh failed (%s): %s", response.status, summarize_payload(response.data))
        return None
    token_data = {**response.data, "obtained_at": time.time()}
    atomic_write_text(config.token_file, json.dumps(token_data, indent=2))
    logger.info("Token refreshed." if refreshing else "Token saved.")
    return token_data
