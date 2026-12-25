"""HTTP REST API and static file server using Python stdlib + Pydantic + SQLite."""

from __future__ import annotations

import json
import mimetypes
import re
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from pydantic import ValidationError

from auth import create_session_token, verify_password, verify_session_token
from config import SESSION_COOKIE_NAME, SESSION_TTL_SECONDS, STATIC_DIR
from db import Database
from schemas import (
    ContactMessageIn,
    LoginIn,
    MessagePatchIn,
    ProfilePatchIn,
    ProjectIn,
    ProjectPatchIn,
)

MAX_BODY_BYTES = 1_000_000  # 1 MB safety limit

mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")


def _format_validation_error(err: ValidationError) -> list[dict[str, str]]:
    items = []
    for e in err.errors():
        loc = ".".join(str(x) for x in e.get("loc", []))
        msg = str(e.get("msg", "Invalid value")).replace("Value error, ", "")
        items.append({"field": loc, "message": msg})
    return items


def make_handler(db: Database, static_dir: Path = STATIC_DIR):
    """Create a request handler class bound to a specific Database instance."""

    class PortfolioHandler(BaseHTTPRequestHandler):
        server_version = "BinisaPortfolioAPI/1.0"

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            print(f"[api] {self.address_string()} - {format % args}")

        # ---------- Helpers ----------
        def _send_security_headers(self) -> None:
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "SAMEORIGIN")
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                "script-src 'self'; img-src 'self' data:; connect-src 'self'; "
                "base-uri 'self'; form-action 'self'; frame-ancestors 'self'",
            )

        def _send_json(
            self,
            payload: Any,
            status: int = HTTPStatus.OK,
            cookies: list[str] | None = None,
        ) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self._send_security_headers()
            if cookies:
                for c in cookies:
                    self.send_header("Set-Cookie", c)
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any] | None:
            length_str = self.headers.get("Content-Length", "0")
            try:
                length = int(length_str)
            except ValueError:
                self._send_json({"error": "Invalid Content-Length header."}, 400)
                return None
            if length < 0 or length > MAX_BODY_BYTES:
                self._send_json({"error": "Request payload too large."}, 413)
                return None
            if length == 0:
                return {}
            body = self.rfile.read(length)
            try:
                data = json.loads(body.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                self._send_json({"error": "Invalid JSON body."}, 400)
                return None
            if not isinstance(data, dict):
                self._send_json({"error": "JSON body must be an object."}, 400)
                return None
            return data

        def _current_admin(self) -> dict[str, Any] | None:
            raw_cookie = self.headers.get("Cookie", "")
            if not raw_cookie:
                return None
            jar = SimpleCookie()
            try:
                jar.load(raw_cookie)
            except Exception:
                return None
            morsel = jar.get(SESSION_COOKIE_NAME)
            if not morsel:
                return None
            return verify_session_token(morsel.value)

        def _require_admin(self) -> dict[str, Any] | None:
            session = self._current_admin()
            if not session:
                self._send_json(
                    {"error": "Authentication required. Please sign in at /admin."},
                    HTTPStatus.UNAUTHORIZED,
                )
                return None
            return session

        def _serve_static(self, rel_path: str) -> None:
            clean = unquote(rel_path).lstrip("/")
            if not clean:
                clean = "index.html"
            target = (static_dir / clean).resolve()
            try:
                target.relative_to(static_dir.resolve())
            except ValueError:
                self._send_json({"error": "Forbidden"}, 403)
                return
            if target.is_dir():
                target = target / "index.html"
            if not target.exists() or not target.is_file():
                self._send_json({"error": "Not found"}, 404)
                return
            content_type, _ = mimetypes.guess_type(str(target))
            data = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            if target.suffix in {".html", ".js", ".css"}:
                self.send_header("Cache-Control", "no-cache")
            else:
                self.send_header("Cache-Control", "public, max-age=3600")
            self._send_security_headers()
            self.end_headers()
            self.wfile.write(data)

        # ---------- GET ----------
        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)

            if path == "/api/health":
                stats = db.get_stats()
                self._send_json(
                    {
                        "status": "ok",
                        "database": "sqlite",
                        "stats": stats,
                    }
                )
                return

            if path == "/api/profile":
                profile = db.get_profile()
                if not profile:
                    self._send_json({"error": "Profile not found."}, 404)
                    return
                self._send_json(
                    {
                        "profile": profile,
                        "skills": db.list_skills(),
                        "stats": db.get_stats(),
                    }
                )
                return

            if path == "/api/portfolio":
                category = (qs.get("category", ["all"])[0] or "all").lower()
                has_photo = (static_dir / "photo.jpg").exists() or (static_dir / "photo.png").exists()
                photo_url = "/photo.jpg" if (static_dir / "photo.jpg").exists() else ("/photo.png" if (static_dir / "photo.png").exists() else "")
                self._send_json(
                    {
                        "profile": db.get_profile(),
                        "skills": db.list_skills(),
                        "experiences": db.list_experiences(category=category),
                        "projects": db.list_projects(category=category),
                        "publications": db.list_publications(),
                        "honors": db.list_honors(),
                        "courses": db.list_courses(),
                        "stats": db.get_stats(),
                        "has_photo": has_photo,
                        "photo_url": photo_url,
                    }
                )
                return

            if path == "/api/experience":
                category = (qs.get("category", ["all"])[0] or "all").lower()
                self._send_json({"experiences": db.list_experiences(category=category)})
                return

            if path == "/api/projects":
                category = (qs.get("category", ["all"])[0] or "all").lower()
                featured_only = qs.get("featured", ["false"])[0].lower() in {"1", "true", "yes"}
                query = qs.get("q", [""])[0]
                self._send_json(
                    {
                        "projects": db.list_projects(
                            category=category,
                            featured_only=featured_only,
                            query=query,
                        )
                    }
                )
                return

            m = re.fullmatch(r"/api/projects/([a-zA-Z0-9_-]+)", path)
            if m:
                ident = m.group(1)
                project = (
                    db.get_project_by_id(int(ident))
                    if ident.isdigit()
                    else db.get_project_by_slug(ident)
                )
                if not project:
                    self._send_json({"error": "Project not found."}, 404)
                    return
                self._send_json({"project": project})
                return

            if path == "/api/academics":
                self._send_json(
                    {
                        "courses": db.list_courses(),
                        "publications": db.list_publications(),
                        "honors": db.list_honors(),
                    }
                )
                return

            if path == "/api/auth/me":
                session = self._current_admin()
                self._send_json(
                    {
                        "authenticated": bool(session),
                        "username": session["sub"] if session else None,
                    }
                )
                return

            if path == "/api/messages":
                if not self._require_admin():
                    return
                status_filter = (qs.get("status", ["all"])[0] or "all").lower()
                self._send_json({"messages": db.list_messages(status=status_filter)})
                return

            if path == "/api/admin/stats":
                if not self._require_admin():
                    return
                self._send_json(
                    {
                        "stats": db.get_stats(),
                        "recent_messages": db.list_messages()[:5],
                    }
                )
                return

            if path.startswith("/api/"):
                self._send_json({"error": "Endpoint not found."}, 404)
                return

            # Frontend routes
            if path in {"/", "/index.html"}:
                self._serve_static("index.html")
                return
            if path in {"/admin", "/admin/"}:
                self._serve_static("admin.html")
                return
            self._serve_static(path)

        # ---------- POST ----------
        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path

            if path == "/api/contact":
                data = self._read_json()
                if data is None:
                    return
                try:
                    payload = ContactMessageIn.model_validate(data)
                except ValidationError as exc:
                    self._send_json(
                        {
                            "error": "Please fix the highlighted fields.",
                            "details": _format_validation_error(exc),
                        },
                        HTTPStatus.UNPROCESSABLE_ENTITY,
                    )
                    return
                record = db.create_message(payload.model_dump())
                self._send_json(
                    {
                        "ok": True,
                        "message": "Thanks for reaching out! Your message has been saved.",
                        "reference_code": record["reference_code"],
                        "id": record["id"],
                    },
                    HTTPStatus.CREATED,
                )
                return

            if path == "/api/views":
                data = self._read_json()
                if data is None:
                    return
                total = db.record_view(str(data.get("path", "/")))
                self._send_json({"ok": True, "page_views": total})
                return

            if path == "/api/auth/login":
                data = self._read_json()
                if data is None:
                    return
                try:
                    creds = LoginIn.model_validate(data)
                except ValidationError:
                    self._send_json({"error": "Username and password are required."}, 400)
                    return
                admin = db.get_admin(creds.username)
                if not admin or not verify_password(creds.password, admin["password_hash"]):
                    self._send_json({"error": "Invalid username or password."}, 401)
                    return
                token = create_session_token(admin["username"])
                cookie = (
                    f"{SESSION_COOKIE_NAME}={token}; Path=/; HttpOnly; "
                    f"SameSite=Lax; Max-Age={SESSION_TTL_SECONDS}"
                )
                self._send_json(
                    {"ok": True, "username": admin["username"]},
                    cookies=[cookie],
                )
                return

            if path == "/api/auth/logout":
                cookie = f"{SESSION_COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
                self._send_json({"ok": True}, cookies=[cookie])
                return

            if path == "/api/projects":
                if not self._require_admin():
                    return
                data = self._read_json()
                if data is None:
                    return
                try:
                    payload = ProjectIn.model_validate(data)
                except ValidationError as exc:
                    self._send_json(
                        {
                            "error": "Validation failed.",
                            "details": _format_validation_error(exc),
                        },
                        HTTPStatus.UNPROCESSABLE_ENTITY,
                    )
                    return
                created = db.create_project(payload.model_dump())
                self._send_json({"project": created}, HTTPStatus.CREATED)
                return

            self._send_json({"error": "Endpoint not found."}, 404)

        # ---------- PATCH ----------
        def do_PATCH(self) -> None:  # noqa: N802
            path = urlparse(self.path).path

            if path == "/api/profile":
                if not self._require_admin():
                    return
                data = self._read_json()
                if data is None:
                    return
                try:
                    payload = ProfilePatchIn.model_validate(data)
                except ValidationError as exc:
                    self._send_json(
                        {
                            "error": "Validation failed.",
                            "details": _format_validation_error(exc),
                        },
                        HTTPStatus.UNPROCESSABLE_ENTITY,
                    )
                    return
                updated = db.update_profile(payload.model_dump(exclude_none=True))
                self._send_json({"profile": updated})
                return

            m_proj = re.fullmatch(r"/api/projects/(\d+)", path)
            if m_proj:
                if not self._require_admin():
                    return
                data = self._read_json()
                if data is None:
                    return
                try:
                    payload = ProjectPatchIn.model_validate(data)
                except ValidationError as exc:
                    self._send_json(
                        {
                            "error": "Validation failed.",
                            "details": _format_validation_error(exc),
                        },
                        HTTPStatus.UNPROCESSABLE_ENTITY,
                    )
                    return
                updated = db.update_project(
                    int(m_proj.group(1)), payload.model_dump(exclude_none=True)
                )
                if not updated:
                    self._send_json({"error": "Project not found."}, 404)
                    return
                self._send_json({"project": updated})
                return

            m_msg = re.fullmatch(r"/api/messages/(\d+)", path)
            if m_msg:
                if not self._require_admin():
                    return
                data = self._read_json()
                if data is None:
                    return
                try:
                    payload = MessagePatchIn.model_validate(data)
                except ValidationError as exc:
                    self._send_json(
                        {
                            "error": "Validation failed.",
                            "details": _format_validation_error(exc),
                        },
                        HTTPStatus.UNPROCESSABLE_ENTITY,
                    )
                    return
                updated = db.update_message_status(int(m_msg.group(1)), payload.status)
                if not updated:
                    self._send_json({"error": "Message not found."}, 404)
                    return
                self._send_json({"message": updated})
                return

            self._send_json({"error": "Endpoint not found."}, 404)

        # ---------- DELETE ----------
        def do_DELETE(self) -> None:  # noqa: N802
            path = urlparse(self.path).path

            m_proj = re.fullmatch(r"/api/projects/(\d+)", path)
            if m_proj:
                if not self._require_admin():
                    return
                if not db.delete_project(int(m_proj.group(1))):
                    self._send_json({"error": "Project not found."}, 404)
                    return
                self._send_json({"ok": True})
                return

            m_msg = re.fullmatch(r"/api/messages/(\d+)", path)
            if m_msg:
                if not self._require_admin():
                    return
                if not db.delete_message(int(m_msg.group(1))):
                    self._send_json({"error": "Message not found."}, 404)
                    return
                self._send_json({"ok": True})
                return

            self._send_json({"error": "Endpoint not found."}, 404)

    return PortfolioHandler


def create_server(host: str, port: int, db: Database) -> ThreadingHTTPServer:
    handler = make_handler(db)
    return ThreadingHTTPServer((host, port), handler)
