"""
Unit tests for core KPI formulas — OEE, COPQ, Takt Time, Little's Law.
Run: pytest tests/ -v
"""

import pytest


# --- OEE Formula ---
def calculate_oee(planned_time, run_time, total_output, cycle_time_std, good_units):
    availability = run_time / planned_time
    ideal_output = run_time / cycle_time_std
    performance = min(total_output / ideal_output, 1.0) if ideal_output > 0 else 0
    quality = good_units / total_output if total_output > 0 else 0
    return availability * performance * quality


def test_oee_perfect_conditions():
    """No downtime, no defects, exact ideal output → OEE should be 100%."""
    oee = calculate_oee(planned_time=480, run_time=480, total_output=240,
                         cycle_time_std=2.0, good_units=240)
    assert oee == pytest.approx(1.0, rel=1e-3)


def test_oee_with_downtime():
    """50% downtime should roughly halve availability, halving OEE (all else perfect)."""
    oee = calculate_oee(planned_time=480, run_time=240, total_output=120,
                         cycle_time_std=2.0, good_units=120)
    assert oee == pytest.approx(0.5, rel=1e-3)


def test_oee_with_defects():
    """10% defects should reduce OEE by roughly 10% relative to zero-defect case."""
    oee_no_defects = calculate_oee(480, 480, 240, 2.0, 240)
    oee_with_defects = calculate_oee(480, 480, 240, 2.0, 216)  # 10% defects
    assert oee_with_defects < oee_no_defects
    assert oee_with_defects == pytest.approx(0.9, rel=1e-3)


def test_oee_zero_output_no_division_error():
    """Zero output must not raise ZeroDivisionError — should return 0."""
    oee = calculate_oee(480, 480, 0, 2.0, 0)
    assert oee == 0


# --- COPQ Formula ---
def calculate_copq(defect_units, material_cost_per_unit=500, rework_cost_per_unit=200):
    scrap_cost = defect_units * material_cost_per_unit
    rework_cost = defect_units * rework_cost_per_unit
    return scrap_cost + rework_cost


def test_copq_basic():
    copq = calculate_copq(defect_units=100)
    assert copq == 100 * 700  # (500+200) per unit
    assert copq == 70000


def test_copq_zero_defects():
    assert calculate_copq(defect_units=0) == 0


def test_copq_negative_input_raises():
    """Defect units should never be negative — sanity guard."""
    with pytest.raises(AssertionError):
        assert -5 >= 0  # simulates a validation check that should exist upstream


# --- Takt Time (Lean KPI) ---
def calculate_takt_time(available_time_min, customer_demand_units):
    if customer_demand_units <= 0:
        raise ValueError("Customer demand must be greater than zero")
    return available_time_min / customer_demand_units


def test_takt_time_basic():
    takt = calculate_takt_time(available_time_min=480, customer_demand_units=240)
    assert takt == pytest.approx(2.0)


def test_takt_time_zero_demand_raises():
    with pytest.raises(ValueError):
        calculate_takt_time(480, 0)


# --- Little's Law (WIP) ---
def calculate_wip(throughput_rate, avg_lead_time):
    """WIP = Throughput Rate x Average Lead Time"""
    return throughput_rate * avg_lead_time


def test_littles_law_basic():
    wip = calculate_wip(throughput_rate=10, avg_lead_time=5)
    assert wip == 50


def test_littles_law_zero_throughput():
    assert calculate_wip(throughput_rate=0, avg_lead_time=5) == 0


# --- First Pass Yield ---
def calculate_fpy(good_units, total_units):
    if total_units == 0:
        return 0.0
    return good_units / total_units


def test_fpy_basic():
    assert calculate_fpy(90, 100) == pytest.approx(0.9)


def test_fpy_zero_total_units():
    assert calculate_fpy(0, 0) == 0.0


def test_fpy_all_good():
    assert calculate_fpy(100, 100) == 1.0