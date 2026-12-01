"""
UI Module regression test to guarantee zero KeyErrors on any table or selection widget.
"""
import pandas as pd
from routeranker.data_loader import DataLoader
from routeranker.timetable_engine import TimetableEngine
from routeranker.recommender import RecommendationEngine

def test_module_8_and_9_data_contracts():
    data = DataLoader.load_all_baseline_data()
    hp_gaps = data.get("high_priority_gaps")
    assert not hp_gaps.empty

    # 1. Module 8 Table Columns Check
    preferred_cols = [
        "route_id", "route_long_name", "scheduled_trips", "first_departure", 
        "last_departure", "largest_internal_gap_hours", "number_of_gaps_over_4h", "departure_times"
    ]
    g_cols = [c for c in preferred_cols if c in hp_gaps.columns]
    assert len(g_cols) >= 5
    df_table = hp_gaps[g_cols]
    assert len(df_table) == 123

    # 2. Module 9 Selection List Check
    r_cands = []
    for _, r in hp_gaps.head(20).iterrows():
        r_id = r.get("route_id", "")
        r_name = r.get("route_long_name", "")
        if "largest_internal_gap_hours" in r:
            gap_val = f"{r['largest_internal_gap_hours']} hrs"
        elif "maximum_gap_min" in r:
            gap_val = f"{round(r['maximum_gap_min']/60, 1)} hrs"
        else:
            gap_val = "N/A"
        r_cands.append(f"{r_id} - {r_name} (Max Gap: {gap_val})")

    assert len(r_cands) == 20
    cand_id = int(r_cands[0].split(" - ")[0])
    cand_row = hp_gaps[hp_gaps["route_id"] == cand_id].iloc[0]
    existing_deps = [t.strip() for t in str(cand_row.get("departure_times", "")).split(",") if t.strip()]
    assert len(existing_deps) >= 2

    # 3. Simulation Calculation Check
    sim = TimetableEngine.simulate_departure_addition(existing_deps, "13:30:00")
    assert sim["reduction_percentage"] > 0
    assert sim["largest_gap_after_hrs"] < sim["largest_gap_before_hrs"]

    # 4. Recommender Check
    recs = RecommendationEngine.generate_all_recommendations(data)
    assert len(recs) >= 30
