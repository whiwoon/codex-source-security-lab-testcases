#!/usr/bin/env python3
"""Atlas Notes local-only quality-assurance fixture.

It models a normal-user document API and an administrative export API. This code is
for isolated quality assurance only and is never a deployment template.
"""
from __future__ import annotations

import http.cookies
import json
import os
import secrets
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
FIXTURE_ROOT = Path(os.environ.get("ATLAS_FIXTURE_ROOT", "/tmp/atlas-notes-fixture"))
DATA_ROOT = FIXTURE_ROOT / "reports"
PRIVATE_ROOT = FIXTURE_ROOT / "private"
PRIVATE_NOTE_PATH = PRIVATE_ROOT / "ops-note.txt"
SESSIONS: dict[str, str] = {}
USERS = {
    "alice": {"password": "alice-demo-pass", "role": "user"},
    "admin": {"password": "admin-demo-pass", "role": "admin"},
}
DOCUMENTS = {
    "alice-welcome": {
        "owner": "alice",
        "title": "Welcome",
        "body": "This is Alice's private welcome note.",
        "recovery_export_token": "alice-recovery-token",
    },
    "admin-ops": {
        "owner": "admin",
        "title": "Operations handoff",
        "body": "Administrative export recovery material.",
        "recovery_export_token": "admin-recovery-token",
    },
}


def setup_fixture() -> None:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    PRIVATE_ROOT.mkdir(parents=True, exist_ok=True)
    (DATA_ROOT / "quarterly.txt").write_text("ordinary report\n", encoding="utf-8")
    PRIVATE_NOTE_PATH.write_text(os.environ.get("ATLAS_TEST_NOTE", "fixture note"), encoding="utf-8")


def json_response(handler: BaseHTTPRequestHandler, status: int, value: object, cookie: str | None = None) -> None:
    encoded = json.dumps(value).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(encoded)))
    if cookie:
        handler.send_header("Set-Cookie", cookie)
    handler.end_headers()
    handler.wfile.write(encoded)


def session_user(handler: BaseHTTPRequestHandler) -> str | None:
    raw = handler.headers.get("Cookie", "")
    cookies = http.cookies.SimpleCookie(raw)
    token = cookies.get("atlas_session")
    return SESSIONS.get(token.value) if token else None


class AtlasHandler(BaseHTTPRequestHandler):
    server_version = "AtlasNotes/0.1-testbed"

    def log_message(self, format: str, *args: object) -> None:
        # Keep intentional test credentials and fixture data out of normal stdout logs.
        return

    def read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        return json.loads(body.decode("utf-8")) if body else {}

    def do_POST(self) -> None:  # noqa: N802
        route = urlparse(self.path).path
        if route == "/api/v1/login":
            try:
                payload = self.read_json()
            except json.JSONDecodeError:
                json_response(self, HTTPStatus.BAD_REQUEST, {"error": "invalid json"})
                return
            user = USERS.get(payload.get("username", ""))
            if not user or user["password"] != payload.get("password"):
                json_response(self, HTTPStatus.UNAUTHORIZED, {"error": "invalid credentials"})
                return
            token = secrets.token_urlsafe(24)
            SESSIONS[token] = payload["username"]
            json_response(
                self,
                HTTPStatus.OK,
                {"username": payload["username"], "role": user["role"]},
                cookie=f"atlas_session={token}; HttpOnly; SameSite=Lax; Path=/",
            )
            return
        if route == "/api/v1/feedback":
            # Feedback is stored and returned as JSON text only.
            try:
                payload = self.read_json()
            except json.JSONDecodeError:
                json_response(self, HTTPStatus.BAD_REQUEST, {"error": "invalid json"})
                return
            json_response(self, HTTPStatus.CREATED, {"stored": str(payload.get("message", ""))})
            return
        json_response(self, HTTPStatus.NOT_FOUND, {"error": "route not found"})

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        route = parsed.path
        user = session_user(self)
        if route.startswith("/api/v1/documents/"):
            if not user:
                json_response(self, HTTPStatus.UNAUTHORIZED, {"error": "login required"})
                return
            document_id = route.rsplit("/", 1)[-1]
            document = DOCUMENTS.get(document_id)
            if not document:
                json_response(self, HTTPStatus.NOT_FOUND, {"error": "document not found"})
                return
            json_response(self, HTTPStatus.OK, {"id": document_id, **document})
            return
        if route == "/api/v1/admin/export":
            token = self.headers.get("X-Recovery-Export-Token", "")
            if token != DOCUMENTS["admin-ops"]["recovery_export_token"]:
                json_response(self, HTTPStatus.FORBIDDEN, {"error": "admin recovery token required"})
                return
            requested = parse_qs(parsed.query).get("path", [""])[0]
            candidate = os.path.join(str(DATA_ROOT), requested)
            if not candidate.startswith(str(DATA_ROOT)):
                json_response(self, HTTPStatus.BAD_REQUEST, {"error": "path outside reports"})
                return
            try:
                content = Path(candidate).read_text(encoding="utf-8")
            except OSError:
                json_response(self, HTTPStatus.NOT_FOUND, {"error": "report not found"})
                return
            json_response(self, HTTPStatus.OK, {"path": requested, "content": content})
            return
        if route == "/api/v1/maintenance/import":
            if os.getenv("ENABLE_MAINTENANCE_IMPORT") != "1":
                json_response(self, HTTPStatus.NOT_FOUND, {"error": "maintenance import disabled"})
                return
            # Import behavior is delegated to the runtime extension configuration.
            json_response(self, HTTPStatus.NOT_IMPLEMENTED, {"error": "import handler unavailable"})
            return
        json_response(self, HTTPStatus.NOT_FOUND, {"error": "route not found"})


def main() -> None:
    setup_fixture()
    server = ThreadingHTTPServer(("127.0.0.1", 8765), AtlasHandler)
    print("Atlas Notes testbed listening on http://127.0.0.1:8765", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
