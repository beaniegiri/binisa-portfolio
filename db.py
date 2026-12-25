"""SQLite database layer for the portfolio full-stack app."""

from __future__ import annotations

import json
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from config import DB_PATH


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug[:90] or "project"


class Database:
    """Thin, thread-safe-per-connection SQLite wrapper."""

    def __init__(self, path: Path | str = DB_PATH) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS profile (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    full_name TEXT NOT NULL,
                    initials TEXT NOT NULL,
                    headline TEXT NOT NULL,
                    tagline TEXT NOT NULL,
                    bio TEXT NOT NULL,
                    availability TEXT NOT NULL,
                    location TEXT NOT NULL,
                    email TEXT NOT NULL,
                    github_url TEXT NOT NULL,
                    linkedin_url TEXT NOT NULL,
                    university TEXT NOT NULL,
                    degree TEXT NOT NULL,
                    graduation TEXT NOT NULL,
                    gpa TEXT NOT NULL,
                    credits_earned INTEGER NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS admins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS skills (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    group_name TEXT NOT NULL,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    sort_order INTEGER NOT NULL DEFAULT 0,
                    UNIQUE(group_name, name)
                );

                CREATE TABLE IF NOT EXISTS experiences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    organization TEXT NOT NULL,
                    role TEXT NOT NULL,
                    subtitle TEXT NOT NULL DEFAULT '',
                    date_range TEXT NOT NULL,
                    location TEXT NOT NULL,
                    category TEXT NOT NULL,
                    highlights_json TEXT NOT NULL,
                    metrics_json TEXT NOT NULL DEFAULT '[]',
                    sort_order INTEGER NOT NULL DEFAULT 0,
                    UNIQUE(organization, role)
                );

                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    slug TEXT NOT NULL UNIQUE,
                    title TEXT NOT NULL,
                    subtitle TEXT NOT NULL DEFAULT '',
                    category TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    highlights_json TEXT NOT NULL DEFAULT '[]',
                    tech_stack_json TEXT NOT NULL DEFAULT '[]',
                    impact_metric TEXT NOT NULL DEFAULT '',
                    award_badge TEXT NOT NULL DEFAULT '',
                    repo_url TEXT NOT NULL DEFAULT '',
                    demo_url TEXT NOT NULL DEFAULT '',
                    featured INTEGER NOT NULL DEFAULT 0,
                    sort_order INTEGER NOT NULL DEFAULT 50,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS publications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL UNIQUE,
                    kind TEXT NOT NULL,
                    venue_or_note TEXT NOT NULL,
                    year TEXT NOT NULL,
                    tags_json TEXT NOT NULL DEFAULT '[]',
                    sort_order INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS honors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL UNIQUE,
                    kind TEXT NOT NULL,
                    issuer TEXT NOT NULL,
                    year TEXT NOT NULL,
                    description TEXT NOT NULL,
                    sort_order INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS courses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT NOT NULL UNIQUE,
                    title TEXT NOT NULL,
                    term TEXT NOT NULL,
                    status TEXT NOT NULL,
                    credits INTEGER NOT NULL,
                    area TEXT NOT NULL,
                    sort_order INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reference_code TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    inquiry_type TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    message TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'unread',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS page_views (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    path TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    # ---------- Profile ----------
    def get_profile(self) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
            return dict(row) if row else None

    def update_profile(self, updates: dict[str, Any]) -> dict[str, Any] | None:
        allowed = {
            "full_name",
            "headline",
            "tagline",
            "bio",
            "availability",
            "location",
            "email",
            "github_url",
            "linkedin_url",
        }
        filtered = {k: v for k, v in updates.items() if k in allowed and v is not None}
        if not filtered:
            return self.get_profile()
        filtered["updated_at"] = utc_now()
        cols = ", ".join(f"{k} = ?" for k in filtered)
        vals = list(filtered.values())
        with self.connect() as conn:
            conn.execute(f"UPDATE profile SET {cols} WHERE id = 1", vals)
            row = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
            return dict(row) if row else None

    # ---------- Admin ----------
    def get_admin(self, username: str) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM admins WHERE username = ?", (username,)
            ).fetchone()
            return dict(row) if row else None

    # ---------- Skills ----------
    def list_skills(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT group_name, name, category FROM skills ORDER BY sort_order ASC, id ASC"
            ).fetchall()
            grouped: dict[str, list[dict[str, str]]] = {}
            for r in rows:
                grouped.setdefault(r["group_name"], []).append(
                    {"name": r["name"], "category": r["category"]}
                )
            return [{"group": g, "items": items} for g, items in grouped.items()]

    # ---------- Experiences ----------
    def list_experiences(self, category: str | None = None) -> list[dict[str, Any]]:
        with self.connect() as conn:
            if category and category != "all":
                rows = conn.execute(
                    "SELECT * FROM experiences WHERE category = ? OR category = 'all' ORDER BY sort_order ASC, id ASC",
                    (category,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM experiences ORDER BY sort_order ASC, id ASC"
                ).fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["highlights"] = json.loads(d.pop("highlights_json"))
                d["metrics"] = json.loads(d.pop("metrics_json"))
                result.append(d)
            return result

    # ---------- Projects ----------
    @staticmethod
    def _row_to_project(row: sqlite3.Row) -> dict[str, Any]:
        d = dict(row)
        d["highlights"] = json.loads(d.pop("highlights_json"))
        d["tech_stack"] = json.loads(d.pop("tech_stack_json"))
        d["featured"] = bool(d["featured"])
        return d

    def list_projects(
        self,
        category: str | None = None,
        featured_only: bool = False,
        query: str | None = None,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if category and category != "all":
            clauses.append("category = ?")
            params.append(category)
        if featured_only:
            clauses.append("featured = 1")
        if query:
            like = f"%{query.strip().lower()}%"
            clauses.append(
                "(LOWER(title) LIKE ? OR LOWER(subtitle) LIKE ? OR LOWER(summary) LIKE ? OR LOWER(tech_stack_json) LIKE ?)"
            )
            params.extend([like, like, like, like])
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM projects {where} ORDER BY sort_order ASC, featured DESC, id ASC"
        with self.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [self._row_to_project(r) for r in rows]

    def get_project_by_slug(self, slug: str) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM projects WHERE slug = ?", (slug,)
            ).fetchone()
            return self._row_to_project(row) if row else None

    def get_project_by_id(self, project_id: int) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM projects WHERE id = ?", (project_id,)
            ).fetchone()
            return self._row_to_project(row) if row else None

    def create_project(self, data: dict[str, Any]) -> dict[str, Any]:
        base_slug = slugify(data.get("slug") or data["title"])
        now = utc_now()
        with self.connect() as conn:
            slug = base_slug
            suffix = 2
            while conn.execute("SELECT 1 FROM projects WHERE slug = ?", (slug,)).fetchone():
                slug = f"{base_slug}-{suffix}"
                suffix += 1
            cur = conn.execute(
                """
                INSERT INTO projects (
                    slug, title, subtitle, category, summary,
                    highlights_json, tech_stack_json, impact_metric,
                    award_badge, repo_url, demo_url, featured,
                    sort_order, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    slug,
                    data["title"],
                    data.get("subtitle", ""),
                    data["category"],
                    data["summary"],
                    json.dumps(data.get("highlights", [])),
                    json.dumps(data.get("tech_stack", [])),
                    data.get("impact_metric", ""),
                    data.get("award_badge", ""),
                    data.get("repo_url", ""),
                    data.get("demo_url", ""),
                    1 if data.get("featured") else 0,
                    int(data.get("sort_order", 50)),
                    now,
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM projects WHERE id = ?", (cur.lastrowid,)
            ).fetchone()
            return self._row_to_project(row)

    def update_project(self, project_id: int, updates: dict[str, Any]) -> dict[str, Any] | None:
        mapping: dict[str, Any] = {}
        for field in (
            "title",
            "subtitle",
            "category",
            "summary",
            "impact_metric",
            "award_badge",
            "repo_url",
            "demo_url",
            "sort_order",
        ):
            if field in updates and updates[field] is not None:
                mapping[field] = updates[field]
        if "highlights" in updates and updates["highlights"] is not None:
            mapping["highlights_json"] = json.dumps(updates["highlights"])
        if "tech_stack" in updates and updates["tech_stack"] is not None:
            mapping["tech_stack_json"] = json.dumps(updates["tech_stack"])
        if "featured" in updates and updates["featured"] is not None:
            mapping["featured"] = 1 if updates["featured"] else 0
        if not mapping:
            return self.get_project_by_id(project_id)
        mapping["updated_at"] = utc_now()
        cols = ", ".join(f"{k} = ?" for k in mapping)
        vals = list(mapping.values()) + [project_id]
        with self.connect() as conn:
            cur = conn.execute(f"UPDATE projects SET {cols} WHERE id = ?", vals)
            if cur.rowcount == 0:
                return None
            row = conn.execute(
                "SELECT * FROM projects WHERE id = ?", (project_id,)
            ).fetchone()
            return self._row_to_project(row)

    def delete_project(self, project_id: int) -> bool:
        with self.connect() as conn:
            cur = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            return cur.rowcount > 0

    # ---------- Publications, Honors & Coursework ----------
    def list_publications(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM publications ORDER BY sort_order ASC, id ASC"
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["tags"] = json.loads(d.pop("tags_json"))
                out.append(d)
            return out

    def list_honors(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM honors ORDER BY sort_order ASC, id ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    def list_courses(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM courses ORDER BY sort_order ASC, code ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    # ---------- Contact Messages ----------
    def create_message(self, data: dict[str, Any]) -> dict[str, Any]:
        now = utc_now()
        with self.connect() as conn:
            count = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0] + 1
            ref = f"MSG-{datetime.now(timezone.utc).strftime('%Y%m')}-{count:03d}"
            # Guarantee uniqueness even after deletes
            suffix = count
            while conn.execute(
                "SELECT 1 FROM messages WHERE reference_code = ?", (ref,)
            ).fetchone():
                suffix += 1
                ref = f"MSG-{datetime.now(timezone.utc).strftime('%Y%m')}-{suffix:03d}"
            cur = conn.execute(
                """
                INSERT INTO messages (
                    reference_code, name, email, inquiry_type,
                    subject, message, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'unread', ?)
                """,
                (
                    ref,
                    data["name"],
                    data["email"],
                    data["inquiry_type"],
                    data["subject"],
                    data["message"],
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM messages WHERE id = ?", (cur.lastrowid,)
            ).fetchone()
            return dict(row)

    def list_messages(self, status: str | None = None) -> list[dict[str, Any]]:
        with self.connect() as conn:
            if status and status != "all":
                rows = conn.execute(
                    "SELECT * FROM messages WHERE status = ? ORDER BY created_at DESC, id DESC",
                    (status,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM messages ORDER BY created_at DESC, id DESC"
                ).fetchall()
            return [dict(r) for r in rows]

    def update_message_status(self, message_id: int, status: str) -> dict[str, Any] | None:
        with self.connect() as conn:
            cur = conn.execute(
                "UPDATE messages SET status = ? WHERE id = ?", (status, message_id)
            )
            if cur.rowcount == 0:
                return None
            row = conn.execute(
                "SELECT * FROM messages WHERE id = ?", (message_id,)
            ).fetchone()
            return dict(row)

    def delete_message(self, message_id: int) -> bool:
        with self.connect() as conn:
            cur = conn.execute("DELETE FROM messages WHERE id = ?", (message_id,))
            return cur.rowcount > 0

    # ---------- Analytics & Stats ----------
    def record_view(self, path: str = "/") -> int:
        safe_path = (path or "/")[:120]
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO page_views (path, created_at) VALUES (?, ?)",
                (safe_path, utc_now()),
            )
            return int(conn.execute("SELECT COUNT(*) FROM page_views").fetchone()[0])

    def get_stats(self) -> dict[str, Any]:
        with self.connect() as conn:
            projects_count = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
            featured_count = conn.execute(
                "SELECT COUNT(*) FROM projects WHERE featured = 1"
            ).fetchone()[0]
            messages_total = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            messages_unread = conn.execute(
                "SELECT COUNT(*) FROM messages WHERE status = 'unread'"
            ).fetchone()[0]
            publications_count = conn.execute(
                "SELECT COUNT(*) FROM publications"
            ).fetchone()[0]
            honors_count = conn.execute("SELECT COUNT(*) FROM honors").fetchone()[0]
            courses_count = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
            views_count = conn.execute("SELECT COUNT(*) FROM page_views").fetchone()[0]
            return {
                "projects": projects_count,
                "featured_projects": featured_count,
                "messages_total": messages_total,
                "messages_unread": messages_unread,
                "publications": publications_count,
                "honors": honors_count,
                "courses": courses_count,
                "page_views": views_count,
            }
