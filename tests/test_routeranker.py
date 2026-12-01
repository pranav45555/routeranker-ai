"""
Automated validation and integration tests for RouteRanker AI.
Covers data loading, GTFS schema validation, ML model inference, clustering,
timetable gap calculation, simulation logic, and recommendation tracing.
"""

import pytest
import io
import zipfile
import pandas as pd
import numpy as np

from routeranker.config import NETWORK_BASELINE, RF_EVALUATION, WEEK6_SIMULATION_SUMMARY
from routeranker.data_loader import DataLoader, GTFSValidator
from routeranker.ml_engine import MLEngine
from routeranker.route_analytics import RouteAnalytics
from routeranker.timetable_engine import TimetableEngine
from routeranker.recommender import RecommendationEngine

def test_data_loader_baseline():
    """Verify that baseline datasets are correctly discovered and loaded."""
    data = DataLoader.load_all_baseline_data()
    assert "routes_enriched" in data
    assert not data["routes_enriched"].empty
    assert len(data["routes_enriched"]) == NETWORK_BASELINE["total_routes"]
    assert "route_hours" in data
    assert "identical_patterns" in data
    assert "high_priority_gaps" in data

def test_gtfs_validator_missing_files():
    """Test GTFS validation failure on missing mandatory files."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("routes.txt", "route_id,route_long_name,route_type\n1,Test,3\n")
    buf.seek(0)
    
    class MockUploaded:
        def getvalue(self):
            return buf.getvalue()
        name = "invalid_gtfs.zip"

    res = GTFSValidator.validate_gtfs_zip(MockUploaded())
    assert res["valid"] is False
    assert any("Missing required files" in e for e in res["errors"])

def test_ml_inference_single():
    """Verify that real-time Random Forest inference produces valid probabilities."""
    pred = MLEngine.predict_rf_single(
        active_hours=14.0,
        avg_stops=32.0,
        avg_dist=22.5,
        agency="DTC"
    )
    assert "prediction" in pred
    assert pred["prediction"] in RF_EVALUATION["classes"]
    assert "confidence" in pred
    assert 0 <= pred["confidence"] <= 100
    assert "probabilities" in pred
    assert len(pred["probabilities"]) == 3

def test_feature_importance_consistency():
    """Verify that feature importance rankings are loaded for RF and XGBoost."""
    fi_df = MLEngine.get_feature_importances()
    assert not fi_df.empty
    assert "feature" in fi_df.columns
    assert "random_forest_importance" in fi_df.columns
    # active_route_hours should be top feature (>0.50)
    top_feature = fi_df.iloc[0]["feature"]
    assert top_feature == "active_route_hours"
    assert fi_df.iloc[0]["random_forest_importance"] > 0.50

def test_route_analytics_filtering():
    """Verify multi-criteria route filtering."""
    data = DataLoader.load_all_baseline_data()
    df = data["routes_enriched"]
    
    filtered = RouteAnalytics.filter_routes(
        df,
        agencies=["DIMTS"],
        clusters=[0],
        min_hours=10,
        max_hours=16
    )
    assert not filtered.empty
    assert (filtered["agency_id"] == "DIMTS").all()
    assert (filtered["kmeans_cluster"] == 0).all()
    assert (filtered["active_route_hours"] >= 10).all()
    assert (filtered["active_route_hours"] <= 16).all()

def test_cluster_summary_calculation():
    """Verify K-Means cluster summary aggregation."""
    data = DataLoader.load_all_baseline_data()
    df = data["routes_enriched"]
    
    summary = RouteAnalytics.get_cluster_summary(df)
    assert not summary.empty
    assert len(summary) == NETWORK_BASELINE["kmeans_clusters"]
    assert "route_count" in summary.columns
    assert summary["route_count"].sum() == NETWORK_BASELINE["total_routes"]

def test_timetable_gap_analysis():
    """Verify internal and circular departure gap calculation."""
    departures = ["06:00:00", "09:30:00", "18:00:00"]
    res = TimetableEngine.analyze_departures(departures)
    
    assert res["trip_count"] == 3
    assert res["first_departure"] == "06:00"
    assert res["last_departure"] == "18:00"
    # Internal gaps: (09:30 - 06:00) = 210 min (3.5 hrs), (18:00 - 09:30) = 510 min (8.5 hrs)
    assert res["largest_internal_gap_min"] == 510.0
    assert res["largest_internal_gap_hours"] == 8.5
    # Circular gap: 24:00 - 18:00 (6 hrs) + 06:00 (6 hrs) = 12 hrs (720 min)
    assert res["circular_gap_min"] == 720.0

def test_simulation_optimization_reduction():
    """Verify that adding an intermediate departure reduces the largest gap."""
    existing_deps = ["07:00:00", "19:36:00"]
    proposed_dep = "13:30:00"
    
    sim = TimetableEngine.simulate_departure_addition(existing_deps, proposed_dep)
    assert sim["trips_before"] == 2
    assert sim["trips_after"] == 3
    assert sim["largest_gap_before_hrs"] == 12.6
    assert sim["largest_gap_after_hrs"] == 6.5
    assert sim["reduction_hours"] == 6.1
    assert sim["reduction_percentage"] > 40.0

def test_recommendation_generation_traceability():
    """Verify that generated recommendations contain all traceability fields."""
    data = DataLoader.load_all_baseline_data()
    recs = RecommendationEngine.generate_all_recommendations(data)
    
    assert not recs.empty
    required_fields = [
        "rec_id", "category", "route_identifier", "issue_detected",
        "supporting_evidence", "model_output", "suggested_action",
        "rationale", "limitations", "manual_validation"
    ]
    for field in required_fields:
        assert field in recs.columns
        assert not recs[field].isnull().any()
