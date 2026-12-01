"""
Recommendation engine for RouteRanker AI.
Generates fully transparent, evidence-traceable optimization recommendations.
"""

import pandas as pd
from routeranker.config import RESULTS_DIR

class RecommendationEngine:
    """Produces explainable, evidence-backed transit optimization recommendations."""

    @classmethod
    def generate_all_recommendations(cls, data_dict: dict) -> pd.DataFrame:
        """
        Synthesizes recommendations across all analytical layers:
        - Overlapping route patterns
        - Severe timetable gaps
        - Split-window operating schedules
        - Model disagreement edge cases
        - Low scheduled activity routes
        """
        recs = []
        rec_counter = 1

        # 1. Overlapping Route Candidates (Top Identical Patterns)
        identical_df = data_dict.get("identical_patterns", pd.DataFrame())
        if not identical_df.empty:
            for _, row in identical_df.head(10).iterrows():
                route_a = str(row.get("route_a", ""))
                route_b = str(row.get("route_b", ""))
                shared_stops = row.get("shared_stops", "N/A")
                sim = row.get("jaccard_similarity", 1.0)
                a_trips = row.get("A_distinct_trips", "N/A")
                b_trips = row.get("B_distinct_trips", "N/A")
                
                recs.append({
                    "rec_id": f"REC-OVL-{rec_counter:03d}",
                    "category": "Route Overlap & Coordination",
                    "route_identifier": f"Routes {route_a} & {route_b}",
                    "issue_detected": "Identical stop pattern and high corridor redundancy detected",
                    "supporting_evidence": f"Shared stops: {shared_stops} (Jaccard similarity: {sim:.2f}). Route A trips: {a_trips}, Route B trips: {b_trips}.",
                    "model_output": "High correlation in operational corridor",
                    "suggested_action": "Evaluate corridor consolidation, interlining, or offset departure dispatching",
                    "rationale": "Reduces vehicle bunching, eliminates uncoordinated concurrent dispatch, and balances frequency.",
                    "limitations": "Scheduled GTFS stops only; does not account for passenger origin-destination loads or depot constraints.",
                    "manual_validation": "Inspect terminal stand space, operator assignments, and directional route variants before merging."
                })
                rec_counter += 1

        # 2. Timetable Gap Candidates (>4 Hour Internal Gaps)
        gaps_df = data_dict.get("high_priority_gaps", pd.DataFrame())
        if not gaps_df.empty:
            for _, row in gaps_df.head(10).iterrows():
                r_id = str(row.get("route_id", ""))
                r_name = str(row.get("route_long_name", ""))
                if "largest_internal_gap_hours" in row:
                    gap_hrs = float(row["largest_internal_gap_hours"])
                    max_gap_min = round(gap_hrs * 60, 1)
                else:
                    max_gap_min = float(row.get("maximum_gap_min", 0))
                    gap_hrs = round(max_gap_min / 60.0, 2)
                deps = str(row.get("departure_times", ""))
                
                recs.append({
                    "rec_id": f"REC-GAP-{rec_counter:03d}",
                    "category": "Timetable Gap Mitigation",
                    "route_identifier": f"Route {r_id} ({r_name})",
                    "issue_detected": f"Excessive scheduled service interval detected (Largest gap: {gap_hrs} hours)",
                    "supporting_evidence": f"Max internal gap: {max_gap_min} min ({gap_hrs} hrs). Scheduled departures: {deps}.",
                    "model_output": "Flagged for timetable restructuring",
                    "suggested_action": "Simulate and schedule an intermediate departure during midday service lull",
                    "rationale": "Closes long waiting intervals and provides consistent headways for transit riders.",
                    "limitations": "Reflects published timetable gaps, not dynamic headway regularity or vehicle breakdowns.",
                    "manual_validation": "Verify driver shift rosters, vehicle fleet availability, and midday corridor ridership."
                })
                rec_counter += 1

        # 3. Split-Window Operating Candidates
        split_df = data_dict.get("split_windows", pd.DataFrame())
        if not split_df.empty:
            split_candidates = split_df[split_df["split_window_candidate"] == True]
            for _, row in split_candidates.head(8).iterrows():
                r_id = str(row.get("route_id", ""))
                r_name = str(row.get("route_long_name", ""))
                largest_gap = row.get("largest_gap_min", 0)
                largest_gap_hrs = round(largest_gap / 60.0, 1)

                recs.append({
                    "rec_id": f"REC-SPT-{rec_counter:03d}",
                    "category": "Split-Window Formalization",
                    "route_identifier": f"Route {r_id} ({r_name})",
                    "issue_detected": "Distinct peak-only operating windows separated by large midday hiatus",
                    "supporting_evidence": f"Largest internal pause: {largest_gap_hrs} hours between operating shifts.",
                    "model_output": "Split-window commuter pattern",
                    "suggested_action": "Formalize route designation as Peak-Only Commuter Express service",
                    "rationale": "Clarifies passenger schedule expectations and prevents false assumption of continuous all-day service.",
                    "limitations": "GTFS feeds may combine two separate seasonal or school run schedules under a single route ID.",
                    "manual_validation": "Check whether service is designated as school bus, office shuttle, or dedicated peak tripper."
                })
                rec_counter += 1

        # 4. Model Disagreement Edge Cases (Review Priority)
        comb_df = data_dict.get("combined_analysis", pd.DataFrame())
        if not comb_df.empty and "models_agree" in comb_df.columns:
            disagree_df = comb_df[comb_df["models_agree"] == False]
            routes_enriched = data_dict.get("routes_enriched", pd.DataFrame())
            
            for _, row in disagree_df.head(8).iterrows():
                r_id = str(row.get("route_id", ""))
                rf_p = str(row.get("random_forest_prediction", ""))
                xgb_p = str(row.get("xgboost_prediction", ""))
                
                # Fetch route name
                r_name = "N/A"
                if not routes_enriched.empty:
                    m = routes_enriched[routes_enriched["route_id"].astype(str) == r_id]
                    if not m.empty:
                        r_name = str(m.iloc[0].get("route_long_name", ""))

                recs.append({
                    "rec_id": f"REC-DIS-{rec_counter:03d}",
                    "category": "Model Disagreement Review",
                    "route_identifier": f"Route {r_id} ({r_name})",
                    "issue_detected": f"Classifier boundary conflict: RF predicts '{rf_p}' vs XGBoost predicts '{xgb_p}'",
                    "supporting_evidence": f"Model divergence observed on test validation boundary. Agreement status: False.",
                    "model_output": f"RF: {rf_p} | XGBoost: {xgb_p}",
                    "suggested_action": "Conduct manual planner audit to verify route classification characteristics",
                    "rationale": "Disagreements occur on marginal non-linear feature boundaries that require human domain oversight.",
                    "limitations": "ML classifiers trained on scheduled trip features without farebox or passenger sensor ground truth.",
                    "manual_validation": "Review passenger boarding logs and depot operational notes to assign true service tier."
                })
                rec_counter += 1

        return pd.DataFrame(recs)
