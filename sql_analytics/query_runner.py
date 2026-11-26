"""
Runs any named query from queries.sql against the DB and prints result.
Used to test/demo the SQL analytics layer before wiring to FastAPI.

Fixes:
  - The embedded test query was missing ::NUMERIC on the availability
    ratio — the same omission found (and now fixed) in queries.sql,
    oee.py, security.py, shift.py, and three ML scripts. Fixed here too
    so this file's own demo output is correct.
  - Import path used sys.path.append(.../"database") + `from db_connection
    import get_engine` — a different pattern than the rest of the fixed
    codebase (database.db_connection as a package import, per
    load_data.py's fix). Functionally fine today, but inconsistent, and
    would behave differently from every other file the moment
    db_connection.py needs to do its own relative import of a sibling
    module. Aligned to the same pattern.

Run:
    python sql_analytics/query_runner.py
"""

import sys
from pathlib import Path
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent))
from database.db_connection import get_engine

def run_query(sql: str) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(sql, conn)

if __name__ == "__main__":
    test_query = """
        WITH daily AS (
            SELECT date, plant_id,
                SUM(run_time_min)::NUMERIC / NULLIF(SUM(planned_time_min), 0) AS availability,
                SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) AS quality
            FROM production_records
            GROUP BY date, plant_id
        )
        SELECT date_trunc('week', date) AS week, plant_id,
            ROUND(AVG(availability * quality * 100), 2) AS avg_oee
        FROM daily
        GROUP BY date_trunc('week', date), plant_id
        ORDER BY week LIMIT 10;
    """
    df = run_query(test_query)
    print(df)