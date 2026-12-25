# Binisa Giri — Full-Stack Portfolio & CMS

A full-stack portfolio web app featuring:
- **Modern responsive landing page (`/`)** tailored with Binisa Giri's real experience (Medtronic MLOps, Morgan State CEAMLS research, CyberShield, PRISM, Bias Bounty 1st Place, publications, honors, and curated coursework from Morgan State University).
- **Interactive Role Lens** (`All Work` | `MLOps & Cloud` | `ML & AI Safety` | `Software Eng.`) that filters projects & experience via the REST API and highlights matching skills.
- **Measured Engineering Benchmarks** visualizing Medtronic container reduction (`6.43 GB → 1.04 GB`, `-84%`), CyberShield macro-F1 scores, and KNN n-gram accuracy.
- **Real REST Backend API** built on Python 3.14, **Pydantic v2** validation, and **SQLite** persistence (zero external database setup).
- **Protected Admin Dashboard (`/admin`)** with salted `scrypt` password hashing + HMAC-SHA256 `HttpOnly` session cookies to manage projects (full CRUD), review/archive contact messages, view page analytics, and edit profile details live.

## Quick Start

```bash
cd /Users/binisagiri/.gemini/antigravity/scratch/binisa-portfolio
python3 app.py
```

Then open:
- Portfolio: `http://127.0.0.1:8000`
- Admin Dashboard: `http://127.0.0.1:8000/admin`
  - Default username: `binisa`
  - Default password: `portfolio2026` *(override with `ADMIN_PASSWORD=... python3 app.py`)*

## Run Automated Tests

```bash
pytest -v
```

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `GET` | `/api/health` | Public | Server & SQLite status + counts |
| `GET` | `/api/portfolio` | Public | Full portfolio payload |
| `GET` | `/api/projects?category=&q=&featured=` | Public | Filter & search projects |
| `GET` | `/api/projects/{slug_or_id}` | Public | Single project details |
| `GET` | `/api/experience?category=` | Public | Experience timeline |
| `GET` | `/api/academics` | Public | Coursework, publications & honors |
| `POST` | `/api/contact` | Public | Validate & save contact message |
| `POST` | `/api/views` | Public | Increment page view counter |
| `POST` | `/api/auth/login` | Public | Admin login (`HttpOnly` cookie) |
| `POST` | `/api/auth/logout` | Public | Clear admin session |
| `GET` | `/api/admin/stats` | Admin | KPI summary + recent messages |
| `POST` | `/api/projects` | Admin | Create project |
| `PATCH` | `/api/projects/{id}` | Admin | Update project |
| `DELETE` | `/api/projects/{id}` | Admin | Delete project |
| `GET` | `/api/messages?status=` | Admin | List contact messages |
| `PATCH` | `/api/messages/{id}` | Admin | Update message status (`unread`/`read`/`archived`) |
| `DELETE` | `/api/messages/{id}` | Admin | Delete contact message |
| `PATCH` | `/api/profile` | Admin | Update profile fields |

## Environment Variables

- `HOST` (default `127.0.0.1`)
- `PORT` (default `8000`)
- `PORTFOLIO_DB_PATH` (default `./data/portfolio.db`)
- `ADMIN_USERNAME` (default `binisa`)
- `ADMIN_PASSWORD` (default `portfolio2026`)
- `SECRET_KEY` (auto-generated into `./data/.secret_key` if omitted)
