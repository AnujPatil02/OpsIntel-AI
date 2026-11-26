-- ============================================================
-- OpsIntel AI — Core Schema
-- Fact table for all simulated production records.
-- Converted to a TimescaleDB hypertable for fast time-series
-- queries (rolling OEE, Pareto, trend analysis).
-- ============================================================

-- Drop table if re-running from scratch during development
DROP TABLE IF EXISTS production_records CASCADE;
DROP TABLE IF EXISTS sku_supplier_map CASCADE;
DROP TABLE IF EXISTS dim_supplier CASCADE;
DROP TABLE IF EXISTS dim_ot_asset CASCADE;

CREATE TABLE production_records (
    record_id       BIGSERIAL,
    date            DATE NOT NULL,
    plant_id        INTEGER NOT NULL,
    line_id         INTEGER NOT NULL,
    machine_id      INTEGER NOT NULL,
    shift           VARCHAR(1) NOT NULL CHECK (shift IN ('A', 'B', 'C')),
    sku             VARCHAR(20) NOT NULL,
    planned_time_min NUMERIC(6, 2) NOT NULL CHECK (planned_time_min > 0),
    run_time_min    NUMERIC(6, 2) NOT NULL CHECK (run_time_min >= 0),
    downtime_min    NUMERIC(6, 2) NOT NULL CHECK (downtime_min >= 0),
    downtime_reason VARCHAR(50),
    cycle_time_std  NUMERIC(5, 2) NOT NULL CHECK (cycle_time_std > 0),
    total_output    INTEGER NOT NULL CHECK (total_output >= 0),
    good_units      INTEGER NOT NULL CHECK (good_units >= 0),
    defect_units    INTEGER NOT NULL CHECK (defect_units >= 0),
    loaded_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    -- Composite primary key must include the partitioning column (date) for TimescaleDB
    PRIMARY KEY (record_id, date)
);

-- Convert to hypertable, partitioned by date (time-series optimization)
SELECT create_hypertable('production_records', 'date', if_not_exists => TRUE);

-- Indexes for common analytical query patterns (Step 3 SQL layer)
CREATE INDEX IF NOT EXISTS idx_prod_plant_date ON production_records (plant_id, date);
CREATE INDEX IF NOT EXISTS idx_prod_line_date ON production_records (line_id, date);
CREATE INDEX IF NOT EXISTS idx_prod_machine ON production_records (machine_id);
CREATE INDEX IF NOT EXISTS idx_prod_shift ON production_records (shift);
CREATE INDEX IF NOT EXISTS idx_prod_sku ON production_records (sku);
CREATE INDEX IF NOT EXISTS idx_prod_downtime_reason ON production_records (downtime_reason);

-- Quick sanity view: daily plant-level rollup (used by OEE engine in Step 3-4)
CREATE OR REPLACE VIEW daily_plant_summary AS
SELECT
    date,
    plant_id,
    SUM(planned_time_min) AS total_planned_min,
    SUM(run_time_min)     AS total_run_min,
    SUM(downtime_min)     AS total_downtime_min,
    SUM(total_output)     AS total_output,
    SUM(good_units)       AS total_good_units,
    SUM(defect_units)     AS total_defect_units
FROM production_records
GROUP BY date, plant_id;