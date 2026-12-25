"""Entrypoint to initialize SQLite, seed data, and start the portfolio server."""

from __future__ import annotations

from config import ADMIN_USERNAME, DB_PATH, HOST, PORT
from db import Database
from seed import seed_database
from server import create_server


def main() -> None:
    db = Database(DB_PATH)
    seed_database(db)
    server = create_server(HOST, PORT, db)
    print(f"Binisa Giri Portfolio running at http://{HOST}:{PORT}")
    print(f"Admin dashboard:               http://{HOST}:{PORT}/admin  (user: {ADMIN_USERNAME})")
    print(f"SQLite database:               {DB_PATH}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
