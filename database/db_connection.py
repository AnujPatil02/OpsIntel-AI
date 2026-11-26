"""
Fixes:
  - Debug print ran on every import of this module — which is every
    single API router, every ML script, and every dashboard util file in
    the project — firing dozens of times per app startup/request cycle.
    Gated behind an explicit debug flag instead of always-on.
  - No validation that DB_HOST/PORT/NAME/USER/PASSWORD actually loaded —
    a missing or misnamed .env entry surfaced as a low-level psycopg2
    connection error, not a clear "check your .env" message.
  - DB_USER/DB_PASSWORD were interpolated directly into the connection
    URL string. A password containing @, :, /, or % (common in generated
    passwords) breaks URL parsing silently or produces a malformed
    connection string. Now URL-encoded.
"""
import os
from urllib.parse import quote_plus
import psycopg2
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(dotenv_path=env_path, override=True)

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

_missing = [name for name, val in
            [("DB_HOST", DB_HOST), ("DB_PORT", DB_PORT), ("DB_NAME", DB_NAME),
             ("DB_USER", DB_USER), ("DB_PASSWORD", DB_PASSWORD)] if not val]
if _missing:
    raise RuntimeError(
        f"Missing required .env variable(s): {', '.join(_missing)}. "
        f"Check that {env_path} exists and is populated."
    )

if os.getenv("OPSINTEL_DEBUG_DB"):
    print(f"DEBUG -> connecting to {DB_HOST}:{DB_PORT}, db={DB_NAME}")


def get_connection():
    """Raw psycopg2 connection — used for one-off scripts."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def get_engine() -> Engine:
    """SQLAlchemy engine — used by FastAPI routers, ML scripts, query_runner, pandas.read_sql."""
    user_enc = quote_plus(DB_USER)
    pw_enc = quote_plus(DB_PASSWORD)
    database_url = f"postgresql+psycopg2://{user_enc}:{pw_enc}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    return create_engine(database_url, pool_pre_ping=True)


if __name__ == "__main__":
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT version();")
    print("Connected successfully.")
    print("PostgreSQL version:", cur.fetchone()[0])
    cur.execute("SELECT extname FROM pg_extension WHERE extname = 'timescaledb';")
    result = cur.fetchone()
    print("TimescaleDB extension: ACTIVE" if result else "WARNING: TimescaleDB extension not found.")
    cur.close()
    conn.close()