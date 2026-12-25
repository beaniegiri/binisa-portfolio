"""Build a self-contained static GitHub Pages bundle from the SQLite database."""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path

from config import DB_PATH, STATIC_DIR
from db import Database
from seed import seed_database

DIST_DIR = Path(__file__).resolve().parent / "dist"


def build_static(out_dir: Path = DIST_DIR) -> None:
    db = Database(DB_PATH)
    seed_database(db)

    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "data").mkdir(parents=True, exist_ok=True)

    # Copy photo if user dropped one in static/
    photo_url = ""
    for candidate in ("photo.jpg", "photo.png", "photo.webp"):
        src = STATIC_DIR / candidate
        if src.exists():
            shutil.copy2(src, out_dir / candidate)
            photo_url = f"./{candidate}"
            break

    payload = {
        "profile": db.get_profile(),
        "skills": db.list_skills(),
        "experiences": db.list_experiences(category="all"),
        "projects": db.list_projects(category="all"),
        "publications": db.list_publications(),
        "honors": db.list_honors(),
        "courses": db.list_courses(),
        "stats": db.get_stats(),
        "has_photo": bool(photo_url),
        "photo_url": photo_url,
    }
    (out_dir / "data" / "portfolio.json").write_text(
        json.dumps(payload, indent=2),
        encoding="utf-8",
    )

    shutil.copy2(STATIC_DIR / "styles.css", out_dir / "styles.css")
    shutil.copy2(STATIC_DIR / "app.js", out_dir / "app.js")

    formspree_url = os.environ.get("FORMSPREE_URL", "").strip()
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")

    # Mark page as static mode & make asset paths relative for GitHub Pages subpaths
    meta_tags = '<meta name="portfolio-mode" content="static" />'
    if formspree_url:
        meta_tags += f'\n  <meta name="formspree-url" content="{formspree_url}" />'
    html = html.replace("</head>", f"  {meta_tags}\n</head>", 1)
    html = html.replace('href="/styles.css"', 'href="./styles.css"')
    html = html.replace('src="/app.js"', 'src="./app.js"')

    # Hide the local-only /admin button on the public static site
    html = re.sub(
        r'\s*<a href="/admin" class="nav-admin-link">.*?</a>',
        "",
        html,
        flags=re.S,
    )

    # Clean up copy referencing local /admin & SQLite POST endpoint
    html = html.replace(
        ' and editable in <a href="/admin" style="color: var(--accent); text-decoration: underline;">/admin</a>',
        "",
    )
    html = html.replace(
        'Messages are validated by the backend API and saved directly to SQLite so they appear in the <a href="/admin" style="color: var(--accent); text-decoration: underline;">Admin Inbox</a>.',
        "Send a message directly via email — or connect a free Formspree endpoint in GitHub Actions to receive submissions right in your inbox.",
    )
    hint = "Sent via Formspree" if formspree_url else "Opens pre-filled email draft"
    html = html.replace("POST /api/contact → SQLite", hint)
    html = html.replace("Built with Python REST API, Pydantic &amp; SQLite.", "Hosted free on GitHub Pages.")

    (out_dir / "index.html").write_text(html, encoding="utf-8")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    print(f"Static GitHub Pages build written to: {out_dir}")
    print(f"  - Projects exported: {len(payload['projects'])}")
    print(f"  - Courses exported:  {len(payload['courses'])}")
    print(f"  - Portrait photo:    {photo_url or 'none (using BG monogram)'}")
    print(f"  - Contact mode:      {'Formspree' if formspree_url else 'mailto draft'}")


if __name__ == "__main__":
    build_static()
