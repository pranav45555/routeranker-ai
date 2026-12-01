"""
Configuration and constants for RouteRanker AI.
"""

from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"
BUS_DIR = BASE_DIR / "bus"

# Color Palette (Dark Transit / TransitLens / FlowParse theme)
THEME = {
    "bg_dark": "#0B0F19",
    "bg_card": "#111827",
    "bg_card_hover": "#162033",
    "border": "#1E293B",
    "border_highlight": "#38BDF8",
    "primary": "#00F2FE",
    "secondary": "#38BDF8",
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "purple": "#8B5CF6",
    "text_primary": "#F8FAFC",
    "text_secondary": "#94A3B8",
    "text_muted": "#64748B",
    "accent_glow": "rgba(0, 242, 254, 0.15)",
}

# Model Evaluation Baseline (from actual results)
RF_EVALUATION = {
    "accuracy": 0.8378,
    "macro_f1": 0.6589,
    "weighted_f1": 0.8224,
    "support": 481,
    "classes": ["Higher scheduled activity", "Lower scheduled activity", "Middle range"],
}

# Simulation Aggregates (from Week 6 results)
WEEK6_SIMULATION_SUMMARY = {
    "routes_evaluated": 123,
    "avg_gap_before_hours": 7.69,
    "avg_gap_after_hours": 4.31,
    "reduction_hours": 3.38,
    "reduction_pct": 43.95,
}

# Network Baseline Figures (Delhi GTFS)
NETWORK_BASELINE = {
    "total_routes": 2403,
    "total_trips": 89393,
    "total_stops": 10559,
    "agencies": ["DIMTS", "DTC"],
    "dimts_routes": 1178,
    "dtc_routes": 1225,
    "kmeans_clusters": 2,
    "high_priority_timetable_candidates": 123,
    "identical_pattern_pairs": 20,
    "model_disagreements": 313,
}
