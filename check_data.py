# Prints row count of every table in the opsintel DB
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv(override=True)  # override Windows env vars
engine = create_engine(os.getenv("DATABASE_URL"))

with engine.connect() as conn:
    tables = conn.execute(text(
        "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1"
    )).fetchall()
    if not tables:
        print("NO TABLES FOUND -> schema not created")
    for (t,) in tables:
        n = conn.execute(text(f'SELECT COUNT(*) FROM "{t}"')).scalar()
        print(f"{t:30s} {n}")