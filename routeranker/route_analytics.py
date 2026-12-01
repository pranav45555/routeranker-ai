"""
Route analytics and comparison module for RouteRanker AI.
"""

import pandas as pd
import numpy as np

class RouteAnalytics:
    """Methods for route exploration, filtering, clustering, and overlap analysis."""

    @staticmethod
    def filter_routes(
        df: pd.DataFrame,
        agencies=None,
        clusters=None,
        predictions=None,
        service_groups=None,
        min_hours=0,
        max_hours=24,
        search_query=""
    ) -> pd.DataFrame:
        """Filters route enriched dataframe based on interactive dashboard inputs."""
        if df.empty:
            return df

        filtered = df.copy()

        if agencies:
            filtered = filtered[filtered["agency_id"].isin(agencies)]
        if clusters is not None and len(clusters) > 0:
            filtered = filtered[filtered["kmeans_cluster"].isin(clusters)]
        if predictions:
            filtered = filtered[filtered["random_forest_prediction"].isin(predictions)]
        if service_groups:
            filtered = filtered[filtered["service_activity_group"].isin(service_groups)]

        if "active_route_hours" in filtered.columns:
            filtered = filtered[
                (filtered["active_route_hours"] >= min_hours) & 
                (filtered["active_route_hours"] <= max_hours)
            ]

        if search_query:
            query = str(search_query).strip().lower()
            filtered = filtered[
                filtered["route_id"].astype(str).str.contains(query, case=False, na=False) |
                filtered["route_long_name"].astype(str).str.contains(query, case=False, na=False)
            ]

        return filtered

    @staticmethod
    def get_cluster_summary(df: pd.DataFrame) -> pd.DataFrame:
        """Calculates mean characteristics across K-Means clusters."""
        if df.empty or "kmeans_cluster" not in df.columns:
            return pd.DataFrame()

        summary = df.groupby("kmeans_cluster").agg(
            route_count=("route_id", "count"),
            avg_active_hours=("active_route_hours", "mean"),
            avg_distance_km=("average_trip_distance_km", "mean"),
            avg_stops_per_trip=("average_stops_per_trip", "mean"),
            avg_distinct_trips=("distinct_trips", "mean")
        ).reset_index()

        summary["route_pct"] = (summary["route_count"] / summary["route_count"].sum() * 100).round(1)
        summary["avg_active_hours"] = summary["avg_active_hours"].round(2)
        summary["avg_distance_km"] = summary["avg_distance_km"].round(2)
        summary["avg_stops_per_trip"] = summary["avg_stops_per_trip"].round(1)
        summary["avg_distinct_trips"] = summary["avg_distinct_trips"].round(1)

        return summary
