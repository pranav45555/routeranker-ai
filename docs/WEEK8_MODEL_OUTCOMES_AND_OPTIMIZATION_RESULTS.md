# RouteRanker AI — Model Outcomes & Optimization Results
## Empirical Evaluation of Machine Learning Models and Schedule Interventions
**Production Results Report — Week 8 Deliverable**

---

## 1. Executive Summary of Outcomes

RouteRanker AI was rigorously evaluated across the complete public bus transit network of Delhi (2,403 corridors operated by DTC and DIMTS). The analytical outcomes confirm three core breakthroughs:
1. **High Classification Accuracy (83.78%):** A 300-estimator Random Forest classifier reliably predicts route service intensity tiers with a weighted F1-score of 0.8224 on an independent 481-route test split.
2. **High Inter-Model Consensus (86.97%):** Random Forest and XGBoost classifiers converge on 2,090 routes, effectively isolating 313 complex edge-case corridors for targeted domain review.
3. **Substantial Schedule Gap Reduction (43.95%):** Simulated single-departure schedule adjustments across 123 high-priority gap routes reduced the average maximum midday waiting interval from **7.69 hours to 4.31 hours**, eliminating an average of **3.38 hours of dead service time** per corridor.

---

## 2. Supervised Classification Outcomes

### 2.1 Model Specifications
- **Target Variable:** `service_activity_group` (3 Classes: `Higher scheduled activity`, `Middle range`, `Lower scheduled activity`).
- **Feature Set:** `active_route_hours`, `average_stops_per_trip`, `average_trip_distance_km`, `agency_id_DIMTS`, `agency_id_DTC`.
- **Training Set:** 1,922 routes (80% stratified split).
- **Validation Test Set:** 481 routes (20% held-out test split).

### 2.2 Detailed Classification Performance (Random Forest)
*Source: `results/random_forest_classification_report.csv`*

| Classification Target Class | Precision | Recall | F1-Score | Support (Test Samples) |
|---|:---:|:---:|:---:|:---:|
| **Middle range** | **0.8712** | **0.9274** | **0.8984** | 372 |
| **Lower scheduled activity** | **0.7705** | **0.7833** | **0.7769** | 60 |
| **Higher scheduled activity** | **0.4583** | **0.2245** | **0.3014** | 49 |
| **Overall Model Accuracy** | — | — | **0.8378** | **481** |
| **Macro Average** | **0.7000** | **0.6451** | **0.6589** | 481 |
| **Weighted Average** | **0.8166** | **0.8378** | **0.8224** | 481 |

### 2.3 Confusion Matrix Analysis
Across the 481 validation samples:
- **Middle Range:** 345 routes correctly identified; 14 misclassified as Lower Activity, 13 misclassified as Higher Activity.
- **Lower Scheduled Activity:** 47 routes correctly identified; 13 misclassified as Middle Range, 0 misclassified as Higher Activity.
- **Higher Scheduled Activity:** 11 routes correctly identified; 38 misclassified as Middle Range (conservative boundary bias).

### 2.4 Feature Importance Rankings
*Sources: `results/random_forest_feature_importance.csv` & `results/xgboost_feature_importance.csv`*

```mermaid
xychart-beta
    title "Feature Importance Comparison: Random Forest vs XGBoost"
    x-axis ["active_route_hours", "trip_distance_km", "stops_per_trip", "agency_DIMTS", "agency_DTC"]
    y-axis "Importance Score" 0 --> 0.6
    bar [0.556, 0.237, 0.168, 0.016, 0.023]
    bar [0.510, 0.100, 0.084, 0.156, 0.150]
```

| Operational Feature | Random Forest Weight | XGBoost Weight | Domain Interpretation |
|---|:---:|:---:|---|
| **`active_route_hours`** | **0.5563 (55.6%)** | **0.5100 (51.0%)** | Dominant predictor: operational duration directly dictates service tier |
| **`average_trip_distance_km`** | **0.2373 (23.7%)** | **0.0996 (10.0%)** | Secondary predictor: long-haul routes exhibit distinct trip profiles |
| **`average_stops_per_trip`** | **0.1679 (16.8%)** | **0.0838 (8.4%)** | Spatial stop density indicator |
| **`agency_id_DTC`** | **0.0225 (2.3%)** | **0.1504 (15.0%)** | Operator-level dispatch characteristic |
| **`agency_id_DIMTS`** | **0.0160 (1.6%)** | **0.1562 (15.6%)** | Operator-level dispatch characteristic |

### 2.5 Model Agreement vs Disagreement Breakdown
*Source: `results/week6_combined_route_analysis.csv`*
- **Consensus Corridors (Agreement = True):** **2,090 routes (86.97%)**
- **Divergent Corridors (Agreement = False):** **313 routes (13.03%)**
  - RF Middle Range / XGB Higher Activity: 247 routes
  - RF Lower Activity / XGB Middle Range: 45 routes
  - RF Higher Activity / XGB Middle Range: 21 routes

---

## 3. Unsupervised Route Clustering Outcomes (K-Means)

*Source: `results/kmeans_cluster_profiles.csv` & `results/kmeans_route_clusters.csv`*

The unsupervised clustering pipeline segmented the 2,403 corridors into two primary operational archetypes ($k=2$):

| Archetype Profile | Cluster 0: Standard Urban Network | Cluster 1: Extended Regional Corridors |
|---|:---:|:---:|
| **Route Population** | **2,049 routes (85.27%)** | **354 routes (14.73%)** |
| **Average Trip Distance** | **22.94 km** | **27.52 km (+19.9%)** |
| **Average Stops per Trip** | **32.2 stops** | **37.8 stops (+17.4%)** |
| **Average Active Hours** | **14.1 hours** | **13.8 hours** |
| **Average Scheduled Trips** | **37.2 daily trips** | **36.9 daily trips** |
| **Network Function** | Intra-city local transit, feeder services | Inter-district links, suburban connectors |

---

## 4. Corridor Overlap & Redundancy Outcomes

*Sources: `results/identical_route_pattern_candidates.csv` & `results/week3_overlap_summary.csv`*

Pairwise Jaccard similarity evaluation across 207,692 pairs isolated **20 pairs displaying 100% stop sequence identity (Jaccard = 1.0)**:

| Rank | Route A ID | Route B ID | Shared Stops | Jaccard Similarity | Route A Trips | Route B Trips | Recommended Action |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| **1** | 962 | 1646 | **102** | **1.00** | 10 | 8 | Offset dispatch headways |
| **2** | 362 | 1365 | **94** | **1.00** | 22 | 15 | Interline schedules |
| **3** | 1005 | 1872 | **92** | **1.00** | 8 | 4 | Corridor consolidation |
| **4** | 612 | 1742 | **84** | **1.00** | 8 | 8 | Coordinated headway |
| **5** | 10624 | 10655 | **74** | **1.00** | 4 | 4 | Merge trip schedules |

---

## 5. Schedule Optimization Simulation Outcomes

*Sources: `results/week6_before_after_scenario_comparison.csv` & `results/week6_high_priority_timetable_candidates.csv`*

```mermaid
xychart-beta
    title "Midday Timetable Gap Optimization: Before vs After Simulation"
    x-axis ["Pre-Simulation Baseline", "Post-Simulation Optimized"]
    y-axis "Average Largest Service Gap (Hours)" 0 --> 9
    bar [7.69, 4.31]
```

### 5.1 Aggregate Benchmark Across 123 High-Priority Corridors
- **Target Selection:** Corridors with scheduled internal gaps exceeding 4.0 hours.
- **Intervention:** Deterministic insertion of a single hypothetical departure during the longest service lull.
- **Empirical Results:**
  - **Routes Evaluated:** 123 corridors
  - **Average Largest Gap Before Simulation:** **7.69 hours**
  - **Average Largest Gap After Simulation:** **4.31 hours**
  - **Net Reduction in Dead Time:** **-3.38 hours per corridor**
  - **Relative Headway Improvement:** **-43.95% reduction in maximum waiting window**

### 5.2 Case Study: Route 526 (836EDOWN)
- **Baseline Timetable:** 2 scheduled departures (`07:00:00`, `19:36:00`).
- **Pre-Simulation Largest Gap:** 12 hours 36 minutes (12.60 hours).
- **Simulated Intervention:** Insertion of 1 departure at `13:30:00`.
- **Post-Simulation Departures:** `07:00:00`, `13:30:00`, `19:36:00`.
- **Post-Simulation Largest Gap:** 6 hours 30 minutes (6.50 hours).
- **Outcome:** **6.10 hours of dead time eliminated (48.41% reduction)** with only +1 vehicle trip.
