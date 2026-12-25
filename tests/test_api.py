"""Integration tests for Binisa Giri's full-stack portfolio REST API."""

from __future__ import annotations

import sys
import threading
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import ADMIN_PASSWORD, ADMIN_USERNAME
from db import Database
from seed import seed_database
from server import create_server


@pytest.fixture()
def api_server(tmp_path: Path):
    db = Database(tmp_path / "test_portfolio.db")
    seed_database(db)
    server = create_server("127.0.0.1", 0, db)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://{host}:{port}"
    try:
        yield base_url
    finally:
        server.shutdown()
        server.server_close()


def _login(base_url: str) -> requests.Session:
    session = requests.Session()
    res = session.post(
        f"{base_url}/api/auth/login",
        json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
    )
    assert res.status_code == 200
    assert res.json()["ok"] is True
    return session


def test_health_and_seeded_portfolio(api_server: str) -> None:
    health = requests.get(f"{api_server}/api/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert body["database"] == "sqlite"
    assert body["stats"]["projects"] >= 8

    portfolio = requests.get(f"{api_server}/api/portfolio").json()
    assert portfolio["profile"]["full_name"] == "Binisa Giri"
    assert portfolio["profile"]["gpa"] == "3.915"
    assert len(portfolio["experiences"]) == 2
    assert len(portfolio["publications"]) == 3
    assert any(p["slug"] == "cybershield" for p in portfolio["projects"])


def test_project_filtering_and_search(api_server: str) -> None:
    mlops = requests.get(f"{api_server}/api/projects?category=mlops").json()["projects"]
    assert len(mlops) >= 2
    assert all(p["category"] == "mlops" for p in mlops)

    search = requests.get(f"{api_server}/api/projects?q=sagemaker").json()["projects"]
    assert any("Cardiac" in p["title"] for p in search)

    detail = requests.get(f"{api_server}/api/projects/cybershield")
    assert detail.status_code == 200
    assert detail.json()["project"]["award_badge"] == "$1,500 Mini-Grant"

    missing = requests.get(f"{api_server}/api/projects/does-not-exist")
    assert missing.status_code == 404


def test_contact_validation_and_persistence(api_server: str) -> None:
    bad = requests.post(
        f"{api_server}/api/contact",
        json={
            "name": "A",
            "email": "not-an-email",
            "subject": "Hi",
            "message": "short",
        },
    )
    assert bad.status_code == 422
    assert len(bad.json()["details"]) >= 2

    good = requests.post(
        f"{api_server}/api/contact",
        json={
            "name": "Grace Hopper",
            "email": "grace@example.com",
            "inquiry_type": "Recruiting / Role",
            "subject": "MLOps New Grad Interview",
            "message": "We loved your Medtronic SageMaker optimization project and would like to chat.",
        },
    )
    assert good.status_code == 201
    assert good.json()["reference_code"].startswith("MSG-")

    # Unauthenticated access to inbox is rejected
    unauth = requests.get(f"{api_server}/api/messages")
    assert unauth.status_code == 401

    # Admin can read, mark read, and delete the message
    session = _login(api_server)
    msgs = session.get(f"{api_server}/api/messages").json()["messages"]
    created = next(m for m in msgs if m["email"] == "grace@example.com")
    assert created["status"] == "unread"

    patched = session.patch(
        f"{api_server}/api/messages/{created['id']}",
        json={"status": "read"},
    )
    assert patched.status_code == 200
    assert patched.json()["message"]["status"] == "read"

    deleted = session.delete(f"{api_server}/api/messages/{created['id']}")
    assert deleted.status_code == 200


def test_admin_project_crud_and_profile_update(api_server: str) -> None:
    assert (
        requests.post(
            f"{api_server}/api/projects",
            json={
                "title": "Blocked",
                "category": "mlops",
                "summary": "Should not succeed without auth cookie.",
            },
        ).status_code
        == 401
    )

    session = _login(api_server)
    created_res = session.post(
        f"{api_server}/api/projects",
        json={
            "title": "Model Drift Monitor",
            "subtitle": "Production telemetry prototype",
            "category": "mlops",
            "summary": "Tracks embedding drift and latency regressions on live inference services.",
            "highlights": ["Built streaming PSI checks", "Integrated Prometheus alerts"],
            "tech_stack": ["Python", "Docker", "SQLite"],
            "impact_metric": "<15ms overhead",
            "featured": True,
        },
    )
    assert created_res.status_code == 201
    proj_id = created_res.json()["project"]["id"]

    updated = session.patch(
        f"{api_server}/api/projects/{proj_id}",
        json={"impact_metric": "<10ms overhead"},
    )
    assert updated.status_code == 200
    assert updated.json()["project"]["impact_metric"] == "<10ms overhead"

    prof = session.patch(
        f"{api_server}/api/profile",
        json={"availability": "Interviewing for Summer 2027"},
    )
    assert prof.status_code == 200
    assert prof.json()["profile"]["availability"] == "Interviewing for Summer 2027"

    assert session.delete(f"{api_server}/api/projects/{proj_id}").status_code == 200


def test_static_pages_and_views(api_server: str) -> None:
    home = requests.get(f"{api_server}/")
    assert home.status_code == 200
    assert "Binisa Giri" in home.text

    admin_page = requests.get(f"{api_server}/admin")
    assert admin_page.status_code == 200
    assert "Portfolio Admin" in admin_page.text

    view = requests.post(f"{api_server}/api/views", json={"path": "/"})
    assert view.status_code == 200
    assert view.json()["page_views"] >= 1
