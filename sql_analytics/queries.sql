-- OpsIntel AI — SQL Analytics Layer (20+ queries)
-- Window functions, CTEs, ROLLUP, Pareto analysis
-- ============================================================

-- 1. OEE per plant per day (base calculation used by many queries below)
-- Availability = run_time/planned_time, Performance = actual/ideal output, Quality = good/total
CREATE OR REPLACE VIEW oee_daily_plant AS
SELECT
    date,
    plant_id,
    SUM(run_time_min)::NUMERIC / NULLIF(SUM(planned_time_min), 0) AS availability,
    SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) AS quality,
    SUM(total_output)::NUMERIC / NULLIF(SUM(run_time_min) / AVG(cycle_time_std), 0) AS performance
FROM production_records
GROUP BY date, plant_id;

-- 2. Full OEE score per plant per day (combines the 3 components)
CREATE OR REPLACE VIEW oee_score_daily AS
SELECT
    date, plant_id,
    ROUND((availability * performance * quality * 100)::NUMERIC, 2) AS oee_pct
FROM oee_daily_plant;

-- 3. Weekly OEE ranking per plant using window function (ROW_NUMBER)
SELECT
    date_trunc('week', date) AS week,
    plant_id,
    ROUND(AVG(oee_pct), 2) AS avg_oee,
    ROW_NUMBER() OVER (PARTITION BY date_trunc('week', date) ORDER BY AVG(oee_pct) DESC) AS oee_rank
FROM oee_score_daily
GROUP BY date_trunc('week', date), plant_id
ORDER BY week, oee_rank;

-- 4. Rolling 7-day OEE per line using window frame
SELECT
    date, plant_id, line_id,
    ROUND(AVG(good_units::NUMERIC / NULLIF(total_output, 0)) OVER (
        PARTITION BY plant_id, line_id ORDER BY date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) * 100, 2) AS rolling_7day_quality_pct
FROM (
    SELECT date, plant_id, line_id, SUM(good_units) AS good_units, SUM(total_output) AS total_output
    FROM production_records GROUP BY date, plant_id, line_id
) t
ORDER BY plant_id, line_id, date;

-- 5. CTE-based downtime Pareto — top 5 reason codes by cumulative contribution
WITH downtime_totals AS (
    SELECT plant_id, downtime_reason, SUM(downtime_min) AS total_downtime
    FROM production_records
    WHERE downtime_reason != 'None'
    GROUP BY plant_id, downtime_reason
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY plant_id ORDER BY total_downtime DESC) AS rnk
    FROM downtime_totals
)
SELECT * FROM ranked WHERE rnk <= 5 ORDER BY plant_id, rnk;

-- 6. Shift performance ranking within plant using DENSE_RANK
SELECT
    plant_id, shift,
    ROUND(AVG(good_units::NUMERIC / NULLIF(total_output, 0)) * 100, 2) AS avg_quality_pct,
    DENSE_RANK() OVER (PARTITION BY plant_id ORDER BY AVG(good_units::NUMERIC / NULLIF(total_output, 0)) DESC) AS shift_rank
FROM production_records
GROUP BY plant_id, shift
ORDER BY plant_id, shift_rank;

-- 7. First-pass yield trend by SKU (GROUP BY + HAVING threshold filter)
SELECT
    sku,
    ROUND(SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) * 100, 2) AS fpy_pct
FROM production_records
GROUP BY sku
HAVING SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) < 0.95
ORDER BY fpy_pct ASC;

-- 8. Defect type Pareto using ROLLUP (by plant, with grand total row)
SELECT plant_id, downtime_reason, SUM(defect_units) AS total_defects
FROM production_records
GROUP BY ROLLUP(plant_id, downtime_reason)
ORDER BY plant_id NULLS LAST, total_defects DESC;

-- 9. Machine utilization ranking (run_time / planned_time per machine)
SELECT
    machine_id, plant_id, line_id,
    ROUND(SUM(run_time_min)::NUMERIC / NULLIF(SUM(planned_time_min), 0) * 100, 2) AS utilization_pct,
    RANK() OVER (ORDER BY SUM(run_time_min)::NUMERIC / NULLIF(SUM(planned_time_min), 0) DESC) AS utilization_rank
FROM production_records
GROUP BY machine_id, plant_id, line_id;

-- 10. Line-wise OEE deviation from plant average (per day)
WITH line_oee AS (
    SELECT date, plant_id, line_id,
        good_units::NUMERIC / NULLIF(total_output, 0) AS quality
    FROM (
        SELECT date, plant_id, line_id, SUM(good_units) AS good_units, SUM(total_output) AS total_output
        FROM production_records GROUP BY date, plant_id, line_id
    ) t
),
plant_avg AS (
    SELECT date, plant_id, AVG(quality) AS plant_avg_quality
    FROM line_oee GROUP BY date, plant_id
)
SELECT l.date, l.plant_id, l.line_id,
    ROUND((l.quality - p.plant_avg_quality) * 100, 2) AS deviation_pct
FROM line_oee l
JOIN plant_avg p ON l.date = p.date AND l.plant_id = p.plant_id
ORDER BY l.date, l.plant_id, l.line_id;

-- 11. Historical OEE trend — monthly average per plant
SELECT date_trunc('month', date) AS month, plant_id, ROUND(AVG(oee_pct), 2) AS avg_oee
FROM oee_score_daily
GROUP BY date_trunc('month', date), plant_id
ORDER BY month, plant_id;

-- 12. Downtime reason frequency using LAG (day-over-day change in downtime)
SELECT
    date, plant_id,
    SUM(downtime_min) AS daily_downtime,
    SUM(downtime_min) - LAG(SUM(downtime_min)) OVER (PARTITION BY plant_id ORDER BY date) AS change_from_prev_day
FROM production_records
GROUP BY date, plant_id
ORDER BY plant_id, date;

-- 13. Top underperforming machines (bottom 10 by quality rate)
SELECT machine_id, plant_id,
    ROUND(SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) * 100, 2) AS quality_pct
FROM production_records
GROUP BY machine_id, plant_id
ORDER BY quality_pct ASC
LIMIT 10;

-- 14. Plant fleet ranking — throughput, defect rate, energy proxy combined
SELECT
    plant_id,
    SUM(total_output) AS total_output,
    ROUND(SUM(defect_units)::NUMERIC / NULLIF(SUM(total_output), 0) * 100, 2) AS defect_rate_pct,
    RANK() OVER (ORDER BY SUM(defect_units)::NUMERIC / NULLIF(SUM(total_output), 0) ASC) AS quality_rank
FROM production_records
GROUP BY plant_id
ORDER BY quality_rank;

-- 15. Shift-wise quality scorecard (FPY, defect rate per shift per line)
SELECT
    plant_id, line_id, shift,
    ROUND(SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) * 100, 2) AS fpy_pct,
    ROUND(SUM(defect_units)::NUMERIC / NULLIF(SUM(total_output), 0) * 100, 2) AS defect_rate_pct
FROM production_records
GROUP BY plant_id, line_id, shift
ORDER BY plant_id, line_id, shift;

-- 16. Changeover time proxy — average downtime per SKU transition day
SELECT sku, ROUND(AVG(downtime_min), 2) AS avg_downtime_min
FROM production_records
WHERE downtime_reason = 'Changeover'
GROUP BY sku
ORDER BY avg_downtime_min DESC;

-- 17. Weekly defect rate trend with direction indicator (vs prior week)
WITH weekly AS (
    SELECT date_trunc('week', date) AS week, plant_id,
        SUM(defect_units)::NUMERIC / NULLIF(SUM(total_output), 0) AS defect_rate
    FROM production_records
    GROUP BY date_trunc('week', date), plant_id
)
SELECT week, plant_id, ROUND(defect_rate * 100, 2) AS defect_rate_pct,
    CASE
        WHEN defect_rate > LAG(defect_rate) OVER (PARTITION BY plant_id ORDER BY week) THEN 'Worsening'
        WHEN defect_rate < LAG(defect_rate) OVER (PARTITION BY plant_id ORDER BY week) THEN 'Improving'
        ELSE 'Stable'
    END AS trend
FROM weekly
ORDER BY plant_id, week;

-- 18. Best and worst line per plant (composite quality score)
SELECT plant_id, line_id, quality_pct FROM (
    SELECT plant_id, line_id,
        ROUND(SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) * 100, 2) AS quality_pct,
        ROW_NUMBER() OVER (PARTITION BY plant_id ORDER BY SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) DESC) AS best_rank,
        ROW_NUMBER() OVER (PARTITION BY plant_id ORDER BY SUM(good_units)::NUMERIC / NULLIF(SUM(total_output), 0) ASC) AS worst_rank
    FROM production_records
    GROUP BY plant_id, line_id
) ranked
WHERE best_rank = 1 OR worst_rank = 1;

-- 19. Downtime reason distribution as percentage of total downtime (plant-wide)
SELECT
    downtime_reason,
    SUM(downtime_min) AS total_min,
    ROUND(SUM(downtime_min) * 100.0 / SUM(SUM(downtime_min)) OVER (), 2) AS pct_of_total_downtime
FROM production_records
WHERE downtime_reason != 'None'
GROUP BY downtime_reason
ORDER BY total_min DESC;

-- 20. Daily plant summary (uses the view created in schema.sql)
SELECT * FROM daily_plant_summary ORDER BY date, plant_id;

-- 21. SKU-level output and defect summary, ranked by volume
SELECT sku,
    SUM(total_output) AS total_output,
    SUM(defect_units) AS total_defects,
    RANK() OVER (ORDER BY SUM(total_output) DESC) AS volume_rank
FROM production_records
GROUP BY sku
ORDER BY volume_rank;
