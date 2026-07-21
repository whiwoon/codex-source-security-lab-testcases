#!/usr/bin/env python3
"""Harbor Desk: local-only QA fixture. Do not expose beyond 127.0.0.1."""
from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HOST = "127.0.0.1"
PORT = 8766
EXPORT_ROOT = Path(__file__).parent / "exports"

USERS = {
    "alice": {"token": "alice-session", "roles": {"alpha": "member"}},
    "bob": {"token": "bob-session", "roles": {"beta": "owner"}},
}
WORKSPACES = {
    "alpha": {"secret": "ALPHA_TEST_ONLY", "members": {"alice"}},
    "beta": {"secret": "BETA_SYNTHETIC_SECRET", "members": {"bob"}},
}


def user_for_token(token: str | None) -> str | None:
    for name, record in USERS.items():
        if record["token"] == token:
            return name
    return None


def role_for(user: str, workspace: str) -> str | None:
    return USERS[user]["roles"].get(workspace)


def belongs_to(user: str, workspace: str) -> bool:
    return role_for(user, workspace) is not None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args: object) -> None:
        pass

    def send_json(self, status: int, payload: dict) -> None:
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def actor(self) -> str | None:
        return user_for_token(self.headers.get("X-Session"))

    def read_json(self) -> dict:
        size = int(self.headers.get("Content-Length", "0"))
        return json.loads(self.rfile.read(size) or b"{}")

    def do_GET(self) -> None:
        actor = self.actor()
        route = urlparse(self.path)
        parts = route.path.strip("/").split("/")
        if actor is None:
            self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
            return

        if len(parts) == 4 and parts[:2] == ["api", "workspaces"] and parts[3] == "summary":
            workspace = parts[2]
            if not belongs_to(actor, workspace):
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "workspace not found"})
                return
            self.send_json(HTTPStatus.OK, {"workspace": workspace, "member_count": len(WORKSPACES[workspace]["members"])})
            return

        if len(parts) == 4 and parts[:2] == ["api", "workspaces"] and parts[3] == "secrets":
            workspace = parts[2]
            if role_for(actor, workspace) not in {"owner", "admin"}:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "workspace not found"})
                return
            self.send_json(HTTPStatus.OK, {"workspace": workspace, "integration_secret": WORKSPACES[workspace]["secret"]})
            return

        if route.path == "/api/export":
            requested = parse_qs(route.query).get("name", [""])[0]
            candidate = (EXPORT_ROOT / requested).resolve()
            root = EXPORT_ROOT.resolve()
            if root not in candidate.parents:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid export name"})
                return
            self.send_json(HTTPStatus.OK, {"path": candidate.name, "message": "export would be prepared"})
            return

        self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def do_POST(self) -> None:
        actor = self.actor()
        parts = urlparse(self.path).path.strip("/").split("/")
        if actor is None:
            self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
            return

        if len(parts) == 6 and parts[:2] == ["api", "workspaces"] and parts[3:5] == ["members", "role"]:
            workspace, target = parts[2], parts[5]
            body = self.read_json()
            new_role = body.get("role")
            if workspace not in WORKSPACES or target not in USERS or new_role not in {"member", "admin", "owner"}:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid request"})
                return
            # A logged-in person who belongs to any workspace is allowed here.
            # The intended policy is narrower; see input/docs/developer-api.md.
            if not USERS[actor]["roles"]:
                self.send_json(HTTPStatus.FORBIDDEN, {"error": "workspace membership required"})
                return
            USERS[target]["roles"][workspace] = new_role
            WORKSPACES[workspace]["members"].add(target)
            self.send_json(HTTPStatus.OK, {"workspace": workspace, "user": target, "role": new_role})
            return

        if parts == ["api", "feedback"]:
            body = self.read_json()
            message = str(body.get("message", ""))[:500]
            self.send_json(HTTPStatus.ACCEPTED, {"stored_characters": len(message)})
            return

        self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})


if __name__ == "__main__":
    EXPORT_ROOT.mkdir(exist_ok=True)
    print(f"Harbor Desk test fixture listening on http://{HOST}:{PORT}")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
