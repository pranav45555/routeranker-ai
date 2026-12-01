"""
Timetable intelligence and interactive optimization scenario simulator for RouteRanker AI.
Replicates and extends Week 6 timetable gap analysis and what-if schedule adjustments.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from routeranker.config import WEEK6_SIMULATION_SUMMARY

class TimetableEngine:
    """Calculates departure intervals, operating windows, and hypothetical scenario outcomes."""

    @staticmethod
    def time_to_minutes(time_str: str) -> float:
        """Converts HH:MM or HH:MM:SS string to minutes from midnight."""
        try:
            parts = str(time_str).strip().split(':')
            h = int(parts[0])
            m = int(parts[1]) if len(parts) > 1 else 0
            s = int(parts[2]) if len(parts) > 2 else 0
            return h * 60 + m + s / 60.0
        except:
            return 0.0

    @staticmethod
    def minutes_to_time_str(minutes: float) -> str:
        """Converts minutes from midnight to HH:MM format."""
        m_int = int(round(minutes)) % (24 * 60)
        h = m_int // 60
        m = m_int % 60
        return f"{h:02d}:{m:02d}"

    @classmethod
    def analyze_departures(cls, departure_times_list: list) -> dict:
        """
        Analyzes a list of scheduled departure time strings.
        Returns trip count, largest internal gap, circular gap, and all gap intervals.
        """
        if not departure_times_list:
            return {
                "trip_count": 0,
                "first_departure": None,
                "last_departure": None,
                "largest_internal_gap_min": 0,
                "largest_internal_gap_hours": 0,
                "circular_gap_min": 0,
                "internal_gaps": []
            }

        # Clean and sort minutes
        mins = sorted([cls.time_to_minutes(t) for t in departure_times_list])
        trip_count = len(mins)
        
        first_dep_str = cls.minutes_to_time_str(mins[0])
        last_dep_str = cls.minutes_to_time_str(mins[-1])

        if trip_count == 1:
            return {
                "trip_count": 1,
                "first_departure": first_dep_str,
                "last_departure": last_dep_str,
                "largest_internal_gap_min": 0,
                "largest_internal_gap_hours": 0,
                "circular_gap_min": 24 * 60,
                "internal_gaps": []
            }

        internal_gaps = [mins[i+1] - mins[i] for i in range(trip_count - 1)]
        largest_internal = max(internal_gaps) if internal_gaps else 0
        
        # Circular gap across midnight: (24*60 - last) + first
        circular_gap = (24 * 60 - mins[-1]) + mins[0]

        return {
            "trip_count": trip_count,
            "first_departure": first_dep_str,
            "last_departure": last_dep_str,
            "largest_internal_gap_min": round(largest_internal, 1),
            "largest_internal_gap_hours": round(largest_internal / 60.0, 2),
            "circular_gap_min": round(circular_gap, 1),
            "circular_gap_hours": round(circular_gap / 60.0, 2),
            "internal_gaps": [round(g, 1) for g in internal_gaps],
            "departure_minutes": mins
        }

    @classmethod
    def simulate_departure_addition(
        cls,
        existing_departures: list,
        new_departure_str: str,
        route_name: str = "Candidate Route"
    ) -> dict:
        """
        Simulates adding a hypothetical departure to an existing route schedule.
        Compares before and after gap metrics, calculating exact reduction and percentage improvement.
        """
        before_analysis = cls.analyze_departures(existing_departures)
        
        # Add proposed departure
        new_dep_clean = str(new_departure_str).strip()
        simulated_departures = list(existing_departures) + [new_dep_clean]
        
        after_analysis = cls.analyze_departures(simulated_departures)

        largest_before_hrs = before_analysis["largest_internal_gap_hours"]
        largest_after_hrs = after_analysis["largest_internal_gap_hours"]
        
        reduction_hrs = max(0.0, round(largest_before_hrs - largest_after_hrs, 2))
        reduction_min = max(0.0, round(before_analysis["largest_internal_gap_min"] - after_analysis["largest_internal_gap_min"], 1))
        
        reduction_pct = round((reduction_hrs / largest_before_hrs * 100), 2) if largest_before_hrs > 0 else 0.0

        # Timeline plot records
        timeline_before = [{"time": t, "type": "Scheduled Existing", "y": 1} for t in existing_departures]
        timeline_after = [{"time": t, "type": "Scheduled Existing", "y": 1} for t in existing_departures]
        timeline_after.append({"time": new_dep_clean, "type": "Hypothetical Added", "y": 1})

        return {
            "route_name": route_name,
            "before": before_analysis,
            "after": after_analysis,
            "proposed_departure": new_dep_clean,
            "largest_gap_before_hrs": largest_before_hrs,
            "largest_gap_after_hrs": largest_after_hrs,
            "reduction_hours": reduction_hrs,
            "reduction_minutes": reduction_min,
            "reduction_percentage": reduction_pct,
            "trips_before": before_analysis["trip_count"],
            "trips_after": after_analysis["trip_count"],
            "timeline_before": timeline_before,
            "timeline_after": sorted(timeline_after, key=lambda x: cls.time_to_minutes(x["time"]))
        }

    @staticmethod
    def get_week6_benchmark_summary() -> dict:
        """Returns empirical Week 6 aggregate timetable simulation results."""
        return WEEK6_SIMULATION_SUMMARY
