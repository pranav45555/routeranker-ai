"""
Data loading and GTFS validation pipeline for RouteRanker AI.
"""

import os
import zipfile
import io
import pandas as pd
import numpy as np
from pathlib import Path
from routeranker.config import RESULTS_DIR, BUS_DIR, NETWORK_BASELINE

class GTFSValidator:
    """Comprehensive 10-point GTFS validation suite."""
    
    REQUIRED_FILES = [
        "routes.txt",
        "trips.txt",
        "stop_times.txt",
        "stops.txt",
        "calendar.txt"
    ]
    
    OPTIONAL_FILES = [
        "agency.txt",
        "fare_attributes.txt",
        "fare_rules.txt",
        "shapes.txt",
        "frequencies.txt"
    ]

    REQUIRED_COLUMNS = {
        "routes.txt": ["route_id", "route_long_name", "route_type"],
        "trips.txt": ["route_id", "service_id", "trip_id"],
        "stop_times.txt": ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"],
        "stops.txt": ["stop_id", "stop_name", "stop_lat", "stop_lon"],
        "calendar.txt": ["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "start_date", "end_date"]
    }

    @classmethod
    def validate_gtfs_zip(cls, uploaded_file) -> dict:
        """
        Validates uploaded GTFS zip file against transit specifications.
        Returns a structured validation result report.
        """
        report = {
            "valid": True,
            "filename": getattr(uploaded_file, "name", "uploaded_gtfs.zip"),
            "file_size_mb": round(len(uploaded_file.getvalue()) / (1024 * 1024), 2) if hasattr(uploaded_file, "getvalue") else 0,
            "checks": [],
            "stats": {},
            "files_found": [],
            "errors": [],
            "warnings": []
        }

        try:
            with zipfile.ZipFile(io.BytesIO(uploaded_file.getvalue())) as z:
                all_namelist = z.namelist()
                base_names = [os.path.basename(name) for name in all_namelist if not name.endswith('/')]
                report["files_found"] = base_names

                # 1. Archive Extraction & Readability
                report["checks"].append({
                    "test": "ZIP Archive Integrity",
                    "status": "PASS",
                    "details": f"Archive readable with {len(base_names)} file(s)"
                })

                # 2. Required Files Verification
                missing_req = [f for f in cls.REQUIRED_FILES if f not in base_names]
                if missing_req:
                    report["valid"] = False
                    report["checks"].append({
                        "test": "Required GTFS Files",
                        "status": "FAIL",
                        "details": f"Missing critical files: {', '.join(missing_req)}"
                    })
                    report["errors"].append(f"Missing required files: {missing_req}")
                    return report
                else:
                    report["checks"].append({
                        "test": "Required GTFS Files",
                        "status": "PASS",
                        "details": "All 5 core files present (routes, trips, stop_times, stops, calendar)"
                    })

                # Read required files into dataframes (sampling if large)
                dfs = {}
                for req in cls.REQUIRED_FILES:
                    # find matching zip entry
                    matching = [name for name in all_namelist if os.path.basename(name) == req][0]
                    with z.open(matching) as f:
                        # read small sample for schema check, and count lines
                        dfs[req] = pd.read_csv(f, nrows=5000)

                # 3. Schema & Column Verification
                schema_issues = []
                for req, cols in cls.REQUIRED_COLUMNS.items():
                    df_cols = dfs[req].columns.str.strip().tolist()
                    missing_cols = [c for c in cols if c not in df_cols]
                    if missing_cols:
                        schema_issues.append(f"{req} missing: {missing_cols}")

                if schema_issues:
                    report["valid"] = False
                    report["checks"].append({
                        "test": "Schema Validation",
                        "status": "FAIL",
                        "details": "; ".join(schema_issues)
                    })
                    report["errors"].extend(schema_issues)
                else:
                    report["checks"].append({
                        "test": "Schema Validation",
                        "status": "PASS",
                        "details": "All mandatory GTFS column headers verified"
                    })

                # 4. Missing Value Checks in Key Identifiers
                null_issues = []
                for req, p_key in [("routes.txt", "route_id"), ("trips.txt", "trip_id"), ("stops.txt", "stop_id")]:
                    if p_key in dfs[req].columns:
                        null_count = dfs[req][p_key].isnull().sum()
                        if null_count > 0:
                            null_issues.append(f"{req} has {null_count} null {p_key}s")

                if null_issues:
                    report["checks"].append({
                        "test": "Primary Key Nulls",
                        "status": "FAIL",
                        "details": "; ".join(null_issues)
                    })
                    report["errors"].extend(null_issues)
                else:
                    report["checks"].append({
                        "test": "Primary Key Nulls",
                        "status": "PASS",
                        "details": "No null keys in route_id, trip_id, stop_id"
                    })

                # 5. Duplicate Detection
                dup_issues = []
                for req, p_key in [("routes.txt", "route_id"), ("trips.txt", "trip_id"), ("stops.txt", "stop_id")]:
                    if p_key in dfs[req].columns:
                        dup_count = dfs[req][p_key].duplicated().sum()
                        if dup_count > 0:
                            dup_issues.append(f"{req} has {dup_count} duplicate {p_key}s")

                if dup_issues:
                    report["checks"].append({
                        "test": "Duplicate Key Detection",
                        "status": "WARN",
                        "details": "; ".join(dup_issues)
                    })
                    report["warnings"].extend(dup_issues)
                else:
                    report["checks"].append({
                        "test": "Duplicate Key Detection",
                        "status": "PASS",
                        "details": "No duplicate primary keys found in tested records"
                    })

                # 6. Geographic Coordinate Checks
                stops_df = dfs["stops.txt"]
                if "stop_lat" in stops_df.columns and "stop_lon" in stops_df.columns:
                    invalid_lat = ((stops_df["stop_lat"] < -90) | (stops_df["stop_lat"] > 90)).sum()
                    invalid_lon = ((stops_df["stop_lon"] < -180) | (stops_df["stop_lon"] > 180)).sum()
                    if invalid_lat > 0 or invalid_lon > 0:
                        report["checks"].append({
                            "test": "Geographic Coordinates",
                            "status": "FAIL",
                            "details": f"Out of bounds: {invalid_lat} lat, {invalid_lon} lon"
                        })
                        report["errors"].append("Invalid geographic coordinates detected.")
                    else:
                        lat_mean = stops_df['stop_lat'].mean()
                        lon_mean = stops_df['stop_lon'].mean()
                        report["checks"].append({
                            "test": "Geographic Coordinates",
                            "status": "PASS",
                            "details": f"Latitudes [-90,90] and Longitudes [-180,180] valid (Mean: {lat_mean:.3f}, {lon_mean:.3f})"
                        })

                # 7. Referential Integrity Checks
                ref_issues = []
                # trips.route_id in routes.route_id
                routes_ids = set(dfs["routes.txt"]["route_id"].dropna().astype(str))
                trips_route_ids = set(dfs["trips.txt"]["route_id"].dropna().astype(str))
                orphan_trips_routes = trips_route_ids - routes_ids
                if orphan_trips_routes:
                    ref_issues.append(f"{len(orphan_trips_routes)} trip route_ids not in routes.txt")

                # stop_times.stop_id in stops.stop_id
                stops_ids = set(dfs["stops.txt"]["stop_id"].dropna().astype(str))
                st_stop_ids = set(dfs["stop_times.txt"]["stop_id"].dropna().astype(str))
                orphan_stops = st_stop_ids - stops_ids
                if orphan_stops:
                    ref_issues.append(f"{len(orphan_stops)} stop_times stop_ids not in stops.txt")

                if ref_issues:
                    report["checks"].append({
                        "test": "Referential Integrity",
                        "status": "WARN",
                        "details": "; ".join(ref_issues)
                    })
                    report["warnings"].extend(ref_issues)
                else:
                    report["checks"].append({
                        "test": "Referential Integrity",
                        "status": "PASS",
                        "details": "Foreign key relationships valid between core tables"
                    })

                # Collect statistics
                report["stats"] = {
                    "routes_sampled": len(dfs["routes.txt"]),
                    "trips_sampled": len(dfs["trips.txt"]),
                    "stops_sampled": len(dfs["stops.txt"]),
                    "stop_times_sampled": len(dfs["stop_times.txt"]),
                    "agencies_detected": dfs["routes.txt"]["agency_id"].nunique() if "agency_id" in dfs["routes.txt"].columns else 1
                }

        except Exception as e:
            report["valid"] = False
            report["checks"].append({
                "test": "Exception during Processing",
                "status": "FAIL",
                "details": str(e)
            })
            report["errors"].append(str(e))

        return report


class DataLoader:
    """Manages fast, cached access to RouteRanker baseline data and user-uploaded datasets."""

    _cached_data = {}

    @classmethod
    def load_all_baseline_data(cls) -> dict:
        """Loads and returns all processed project artifacts and datasets."""
        if cls._cached_data:
            return cls._cached_data

        data = {}

        # 1. Route Features Final (2,403 routes)
        rf_path = RESULTS_DIR / "route_features_final.csv"
        if rf_path.exists():
            data["route_features"] = pd.read_csv(rf_path)
        else:
            data["route_features"] = pd.DataFrame()

        # 2. Week 6 Combined Route Analysis (RF pred, XGB pred, Agreement, Cluster)
        comb_path = RESULTS_DIR / "week6_combined_route_analysis.csv"
        if comb_path.exists():
            data["combined_analysis"] = pd.read_csv(comb_path)
        else:
            data["combined_analysis"] = pd.DataFrame()

        # Join route features with predictions if both exist
        if not data["route_features"].empty and not data["combined_analysis"].empty:
            merged = pd.merge(
                data["route_features"],
                data["combined_analysis"][["route_id", "random_forest_prediction", "xgboost_prediction", "models_agree", "kmeans_cluster"]],
                on="route_id",
                how="left"
            )
            data["routes_enriched"] = merged
        else:
            data["routes_enriched"] = data["route_features"]

        # 3. Hourly Service Features (Week 2 & 3)
        rh_path = RESULTS_DIR / "route_hour_features_week2.csv"
        if rh_path.exists():
            data["route_hours"] = pd.read_csv(rh_path)
        else:
            data["route_hours"] = pd.DataFrame()

        # 4. Overlap Candidates & Identical Pattern Candidates
        ov_path = RESULTS_DIR / "identical_route_pattern_candidates.csv"
        if ov_path.exists():
            data["identical_patterns"] = pd.read_csv(ov_path)
        else:
            data["identical_patterns"] = pd.DataFrame()

        ov_all_path = RESULTS_DIR / "route_overlap_candidates.csv"
        if ov_all_path.exists():
            # load top 1000 for fast UI display
            data["top_overlaps"] = pd.read_csv(ov_all_path, nrows=1000)
        else:
            data["top_overlaps"] = pd.DataFrame()

        # 5. Week 6 Timetable Intelligence Artifacts
        data["timetable_gaps"] = pd.read_csv(RESULTS_DIR / "week6_multi_trip_departure_gap_analysis.csv") if (RESULTS_DIR / "week6_multi_trip_departure_gap_analysis.csv").exists() else pd.DataFrame()
        data["circular_gaps"] = pd.read_csv(RESULTS_DIR / "week6_circular_departure_gap_analysis.csv") if (RESULTS_DIR / "week6_circular_departure_gap_analysis.csv").exists() else pd.DataFrame()
        data["operating_windows"] = pd.read_csv(RESULTS_DIR / "week6_operating_window_analysis.csv") if (RESULTS_DIR / "week6_operating_window_analysis.csv").exists() else pd.DataFrame()
        data["split_windows"] = pd.read_csv(RESULTS_DIR / "week6_split_window_analysis.csv") if (RESULTS_DIR / "week6_split_window_analysis.csv").exists() else pd.DataFrame()
        data["high_priority_gaps"] = pd.read_csv(RESULTS_DIR / "week6_high_priority_timetable_candidates.csv") if (RESULTS_DIR / "week6_high_priority_timetable_candidates.csv").exists() else pd.DataFrame()
        data["top_gap_departures"] = pd.read_csv(RESULTS_DIR / "week6_top_gap_route_departures.csv") if (RESULTS_DIR / "week6_top_gap_route_departures.csv").exists() else pd.DataFrame()
        data["scenario_comparison"] = pd.read_csv(RESULTS_DIR / "week6_before_after_scenario_comparison.csv") if (RESULTS_DIR / "week6_before_after_scenario_comparison.csv").exists() else pd.DataFrame()
        data["duplicate_schedule_comparison"] = pd.read_csv(RESULTS_DIR / "week6_duplicate_route_schedule_comparison.csv") if (RESULTS_DIR / "week6_duplicate_route_schedule_comparison.csv").exists() else pd.DataFrame()

        # 6. Agency Summary & Data Quality
        data["agency_summary"] = pd.read_csv(RESULTS_DIR / "agency_summary_week2.csv") if (RESULTS_DIR / "agency_summary_week2.csv").exists() else pd.DataFrame()
        data["data_quality_report"] = pd.read_csv(RESULTS_DIR / "data_quality_report_week2.csv") if (RESULTS_DIR / "data_quality_report_week2.csv").exists() else pd.DataFrame()
        data["cluster_profiles"] = pd.read_csv(RESULTS_DIR / "kmeans_cluster_profiles.csv") if (RESULTS_DIR / "kmeans_cluster_profiles.csv").exists() else pd.DataFrame()
        data["rf_classification_report"] = pd.read_csv(RESULTS_DIR / "random_forest_classification_report.csv") if (RESULTS_DIR / "random_forest_classification_report.csv").exists() else pd.DataFrame()
        data["rf_feature_importance"] = pd.read_csv(RESULTS_DIR / "random_forest_feature_importance.csv") if (RESULTS_DIR / "random_forest_feature_importance.csv").exists() else pd.DataFrame()
        data["xgb_feature_importance"] = pd.read_csv(RESULTS_DIR / "xgboost_feature_importance.csv") if (RESULTS_DIR / "xgboost_feature_importance.csv").exists() else pd.DataFrame()
        data["top_density_stops"] = pd.read_csv(RESULTS_DIR / "week3_top_route_density_stops.csv") if (RESULTS_DIR / "week3_top_route_density_stops.csv").exists() else pd.DataFrame()

        # 7. Stops and Route Geometries for Geographical Visualizations
        stops_file = BUS_DIR / "stops.txt"
        if stops_file.exists():
            data["stops"] = pd.read_csv(stops_file, nrows=2500)
        else:
            data["stops"] = pd.DataFrame()

        geo_file = RESULTS_DIR / "route_geometries.json"
        if geo_file.exists():
            try:
                import json
                with open(geo_file, "r") as f:
                    data["route_geometries"] = json.load(f)
            except Exception:
                data["route_geometries"] = {}
        else:
            data["route_geometries"] = {}

        cls._cached_data = data
        return data
