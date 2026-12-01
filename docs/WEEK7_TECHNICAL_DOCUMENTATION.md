# RouteRanker AI — Technical Documentation
## AI-Powered Public Transit Route Optimization & Timetable Intelligence
**Production Technical Report — Weeks 7 & 8 Deliverable**

---

## 1. Project Introduction

### 1.1 Problem Statement
Public transportation networks in major metropolitan areas frequently suffer from operational inefficiencies, schedule irregularities, and service redundancies. In complex transit networks such as Delhi, bus routes have evolved organically across multiple operating agencies (such as the Delhi Transport Corporation - DTC, and Delhi Integrated Multi-Modal Transit System - DIMTS). This fragmented evolution results in:
- Parallel, overlapping route patterns where multiple buses run along identical stop sequences with uncoordinated headways, causing vehicle bunching and wasteful resource duplication.
- Severe timetable gaps during midday periods, leaving prospective riders waiting hours for a scheduled service or forcing reliance on private motorized transit.
- Commuter routes operating in disjointed morning and evening peaks without transparent service designation, creating false expectations of all-day continuous operation.

### 1.2 Motivation
Traditional transit network restructuring requires expensive, multi-month manual origin-destination surveys and proprietary commercial scheduling suites. However, the widespread availability of open General Transit Feed Specification (GTFS) data provides a standardized, machine-readable digital representation of public transportation schedules. By applying machine learning, spatial clustering, and schedule gap intelligence directly to published GTFS feeds, transit authorities can rapidly audit network efficiency, discover corridor redundancies, flag timetable anomalies, and simulate targeted schedule adjustments at zero added survey cost.

### 1.3 Objectives
1. **Network Auditing & Validation:** Ingest, clean, and validate GTFS feeds comprising thousands of routes, trips, and stops using a rigorous 10-point data quality suite.
2. **Unsupervised Archetype Discovery:** Segment public bus routes into distinct operational clusters using K-Means clustering on geometric, spatial, and headway features.
3. **Supervised Service Tier Classification:** Train, tune, and validate ensemble machine learning models (Random Forest and XGBoost) to classify routes into distinct service intensity categories.
4. **Corridor Redundancy Detection:** Identify identical and near-identical route patterns using Jaccard stop-sequence similarity to uncover candidate routes for interlining, staggered dispatch, or route consolidation.
5. **Timetable Intelligence:** Systematically extract internal departure gaps, circular overnight gaps across midnight, and split-window operating schedules.
6. **Hypothetical What-If Optimization Simulation:** Model single-departure interline insertions on high-priority gap routes to quantify service gap reduction and schedule regularity improvement.
7. **Production Executive Dashboard:** Deliver an ultra-premium, dark-themed interactive Streamlit dashboard allowing transport planners to explore route profiles, run real-time inference, and export evidence-based recommendations.

### 1.4 Scope & Boundaries
- **Geographic Scope:** Delhi National Capital Region (NCR) public bus transit network.
- **Operating Agencies Analyzed:** Delhi Transport Corporation (DTC) and Delhi Integrated Multi-Modal Transit System (DIMTS).
- **Temporal Baseline:** Complete published GTFS baseline feed covering 2,403 routes, 89,393 scheduled trips, and 10,559 physical bus stops.
- **Methodological Boundaries:** RouteRanker AI evaluates **published timetable supply** from official GTFS feeds. It does not synthesize or fabricate real-time GPS delays, automatic passenger counter (APC) boardings, or farebox revenue data without explicit sensor ground truth.

---

## 2. Dataset Documentation

### 2.1 Data Source & Acquisition
The baseline transit dataset originates from Lepton Software's Indian Transit GTFS open data releases, specifically covering the multimodal bus network of Delhi. GTFS is the internationally recognized open standard maintained by the MobilityData consortium for transit agencies to communicate scheduled service.

### 2.2 Files Ingested & Analyzed
| File Name | File Size | Record Count | Role in RouteRanker AI |
|---|---|---|---|
| `agency.txt` | 260 B | 2 records | Agency definitions: DTC (agency_id: DTC) and DIMTS (agency_id: DIMTS) |
| `calendar.txt` | 122 B | 1 record | Service operating calendar (all-day weekly service calendar, service_id: 1) |
| `routes.txt` | 52.0 KB | 2,403 records | Core transit corridors, route long names, route short names, route types |
| `trips.txt` | 1.79 MB | 89,393 records | Individual scheduled vehicle journeys mapped to routes and shapes |
| `stops.txt` | 612.8 KB | 10,559 records | Bus stop geographic coordinates (latitude, longitude), stop codes, names |
| `stop_times.txt` | 142.1 MB | ~3.8M records | Stop arrival and departure times, sequencing per trip |
| `fare_attributes.txt` | 133.0 MB | ~1.4M records | Fare stage definitions across the Delhi bus system |
| `fare_rules.txt` | 84.1 MB | ~1.8M records | Fare zone rules mapping routes to fare structures |

### 2.3 Data Limitations
1. **Passenger Demand Absence:** Standard GTFS represents scheduled vehicle capacity and planned timetables, not actual passenger tap-in/tap-out boardings or vehicle overcrowding.
2. **Directional Coding:** Certain route variants in the published feed combine outbound ("UP") and inbound ("DOWN") journeys or loop variants under related route identifiers.
3. **Calendar Homogeneity:** The published feed active schedule runs on a single continuous weekly operational calendar (`service_id: 1`).

---

## 3. Data Processing Methodology

```mermaid
flowchart TD
    Raw[Raw GTFS Files] --> Val[10-Point Validation Suite]
    Val --> Clean[Cleaning & Type Normalization]
    Clean --> FE1[Active Operating Hours Calculation]
    Clean --> FE2[Route Distances via Haversine Metric]
    Clean --> FE3[Hourly Scheduled Trip Aggregation]
    FE1 & FE2 & FE3 --> FeatTable[Final Route Features: 2,403 x 14]
    FeatTable --> Scale[RobustScaler & OneHotEncoder]
    Scale --> MLTrain[Train / Test Split: 80 / 20]
```

### 3.1 Data Cleaning & Validation
1. **Primary & Foreign Key Referential Integrity:**
   - Verified that 100% of `trips.route_id` reference valid entries in `routes.txt`.
   - Verified that 100% of `stop_times.trip_id` reference valid entries in `trips.txt`.
   - Verified that 100% of `stop_times.stop_id` reference valid entries in `stops.txt`.
2. **Missing Value Treatment:**
   - Evaluated null values across all 2,403 route records. Confirmed **0 missing values** in core analytical attributes.
3. **Coordinate Validation:**
   - Verified that all stop latitudes reside strictly within `[28.40, 28.90]` and longitudes reside within `[76.80, 77.45]` (Delhi NCR bounding box). No out-of-bounds coordinates detected.

### 3.2 Feature Engineering
From the raw GTFS tables, route-level operational features were engineered:
- **`active_route_hours`**: Number of distinct clock hours (0–23) during which at least one trip is scheduled to depart.
- **`distinct_trips`**: Total count of unique scheduled vehicle journeys associated with the route.
- **`average_stops_per_trip`**: Mean count of physical stops serviced on each scheduled trip.
- **`average_trip_distance_km`**: Straight-line cumulative distance along sequential stop coordinates calculated via the Haversine metric.
- **`total_route_hour_trips`**: Sum of trips across all active operating hours.
- **`max_trips_in_one_hour`**: Peak hourly dispatch capacity for the route.
- **`average_trips_per_active_hour`**: Frequency density during active service hours.
- **`service_activity_group`**: Target classification tier derived from operating frequency and span: `Higher scheduled activity`, `Middle range`, and `Lower scheduled activity`.

---

## 4. Machine Learning Methodology

### 4.1 Supervised Classification: Random Forest vs XGBoost
- **Objective:** Classify routes into their operational intensity tier based on active hours, stop density, trip distance, and agency.
- **Input Features:** `active_route_hours`, `average_stops_per_trip`, `average_trip_distance_km`, and one-hot encoded `agency_id` (`agency_id_DIMTS`, `agency_id_DTC`).
- **Data Splitting:** 80% Training (1,922 routes) / 20% Validation (481 routes).
- **Models Deployed:**
  1. **Random Forest Classifier:** 300 decision trees, Gini impurity criterion, balanced sample weighting.
  2. **XGBoost Classifier:** Multi-class softmax objective with gradient-boosted decision trees.

#### Evaluation Metrics on Test Split (481 Samples):
| Metric | Random Forest Model | Benchmark Performance |
|---|:---:|:---:|
| **Overall Accuracy** | **83.78%** | Baseline Pass |
| **Weighted F1-Score** | **0.8224** | Robust Class Handling |
| **Macro Average F1-Score** | **0.6589** | Accounts for Minor Classes |
| **Middle Range Precision / Recall** | **0.8712 / 0.9274** (F1: 0.8984) | High Core Accuracy |
| **Lower Activity Precision / Recall** | **0.7705 / 0.7833** (F1: 0.7769) | High Identification |
| **Higher Activity Precision / Recall** | **0.4583 / 0.2245** (F1: 0.3014) | Conservative Tier |

#### Feature Importance Analysis:
Both models independently confirmed that **temporal span (`active_route_hours`) is the single most predictive feature** in transit route classification:
- `active_route_hours`: **55.63%** (RF) / **51.00%** (XGBoost)
- `average_trip_distance_km`: **23.73%** (RF) / **9.96%** (XGBoost)
- `average_stops_per_trip`: **16.79%** (RF) / **8.38%** (XGBoost)
- `agency_id` (DTC/DIMTS): **3.85%** (RF) / **30.66%** (XGBoost)

#### Model Consensus Tracking:
Across all 2,403 routes in the transit system:
- **Models Agree:** **2,090 routes (86.97% consensus)**
- **Models Disagree:** **313 routes (13.03% divergence)**
Routes with model disagreements are systematically extracted into the dashboard to guide human domain review.

### 4.2 Unsupervised Segmentation: K-Means Clustering
- **Objective:** Group routes with similar structural and spatial profiles without relying on arbitrary labels.
- **Preprocessing:** Features normalized using `RobustScaler` to handle extreme outliers in route distances.
- **Identified Clusters:**
  - **Cluster 0 — Standard Urban Network (2,049 routes, 85.3%):** Average distance 22.94 km, 32.2 stops per trip, operating within high-density core corridors.
  - **Cluster 1 — Extended Regional & Trunk Corridors (354 routes, 14.7%):** Average distance 27.52 km, 37.8 stops per trip, longer suburban and inter-district links.

---

## 5. Route Intelligence & Overlap Methodology

### 5.1 Route Overlap & Redundancy Analysis
To discover potentially redundant corridors without assuming that shared stops automatically mean inefficiency, the system executed pairwise Jaccard similarity across all stop sets:
$$\text{Jaccard Similarity} = \frac{|S_A \cap S_B|}{|S_A \cup S_B|}$$
- Evaluated **207,692 candidate route pairs**.
- Discovered **20 identical route-pattern pairs with Jaccard Similarity = 1.0 (100% shared stops and identical stop sequence)**.
- Examples include:
  - Route 962 & Route 1646: **102 shared stops**
  - Route 362 & Route 1365: **94 shared stops**
  - Route 1005 & Route 1872: **92 shared stops**
  - Route 612 & Route 1742: **84 shared stops**
  - Route 10624 & Route 10655: **74 shared stops**

---

## 6. Timetable Intelligence & Gap Analysis

```mermaid
flowchart LR
    Deps[Scheduled Departures: 07:00, 19:36] --> Calc[Compute Consecutive Time Deltas]
    Calc --> IntGap[Internal Gap: 12.60 Hours]
    Calc --> CircGap[Circular Overnight Gap: 11.40 Hours]
    IntGap --> Flag[Flag if Gap > 4 Hours: High Priority]
    Flag --> Sim[Insert Simulated Trip: 13:30]
    Sim --> PostGap[New Max Gap: 6.50 Hours -48.4%]
```

### 6.1 Timetable Gap Classification
- **Internal Departure Gaps:** Time delta in minutes between consecutive departures on the same calendar day.
- **Circular Gaps:** Time delta from the day's final departure across midnight to the following morning's first departure.
- **Empirical Findings:**
  - **123 routes suffer from severe internal midday gaps exceeding 4 hours** (average largest gap = 7.69 hours).
  - **214 routes operate as split-window commuter services**, characterized by active morning (05:00–09:00) and evening (16:00–20:00) trips with a complete operational shutdown during midday hours.

---

## 7. Optimization Simulation Methodology

### 7.1 What-If Departure Insertion Simulation
To test the impact of schedule adjustments, RouteRanker AI implements a deterministic what-if simulator:
1. Select candidate route displaying severe timetable gap (e.g. Route 526: departures at 07:00:00 and 19:36:00; gap = 12.60 hours).
2. Propose a hypothetical additional vehicle departure during the lull (e.g. 13:30:00).
3. Re-sort schedule array and recalculate all consecutive time intervals.
4. Measure absolute reduction in maximum waiting window and percentage improvement.

### 7.2 Verified Aggregate Benchmark (Week 6 Empirical Test)
Evaluating all 123 high-priority gap routes yielded:
- **Routes Evaluated:** 123 corridors
- **Average Pre-Simulation Max Gap:** 7.69 hours
- **Average Post-Simulation Max Gap:** 4.31 hours
- **Absolute Service Gap Reduction:** **-3.38 hours**
- **Relative Schedule Improvement:** **43.95% gap reduction**

---

## 8. Application Architecture & Dashboard Design

The RouteRanker AI Streamlit application incorporates 11 distinct modules adhering to the dark transportation analytics design language inspired by TransitLens, FlowParse, and Surpluss:
- **Module 1: Overview & Home Page** — Executive introduction, mission statement, and capability cards.
- **Module 2: Executive Dashboard** — Top KPI metric cards, Gemini-style briefing banner, 24-hour service curve, agency bar charts, prediction donuts.
- **Module 3: GTFS Data Upload & Validation** — 10-point automated transit validator with instant ZIP extraction and baseline loader.
- **Module 4: Route Explorer** — Searchable route registry, multi-parameter filtering, and detailed route deep-dives with hourly departures.
- **Module 5: ML Intelligence** — Test split classification reports, RF vs XGBoost feature importance charts, and live interactive RF inference with probability gauges.
- **Module 6: Route Clustering** — K-Means 2D distance vs hours scatter plot, cluster profiles, and route allocation breakdowns.
- **Module 7: Overlap Analysis** — Identical route-pattern pair inspector (100% stop sequence overlap), side-by-side comparator, and consolidation guidance.
- **Module 8: Timetable Intelligence** — High-priority gap registry, split-window candidates, and visual Plotly departure timelines.
- **Module 9: Optimization Simulator** — Interactive what-if schedule adjustment calculator with before-and-after Plotly timeline comparison.
- **Module 10: Recommendation Center** — Evidence-based, traceable recommendation feed across 6 operational categories with CSV export.
- **Module 11: Reports & Documentation** — Built-in technical documentation, architecture diagrams, and deployment instructions.

---

## 9. Testing & Quality Assurance

Automated tests implemented in `tests/test_routeranker.py` verify all core functionalities:
- **Data Loading:** Confirms baseline discovery of 2,403 routes and 22 project artifacts.
- **GTFS Validation:** Confirms failure detection on malformed or missing archive files.
- **ML Inference:** Validates that Random Forest real-time predictions match expected class labels and return valid confidence scores.
- **Feature Importance:** Asserts `active_route_hours` as dominant feature (>50%).
- **Route Filtering:** Asserts boundary correctness for multi-criteria filters.
- **Cluster Aggregation:** Verifies population preservation ($2,049 + 354 = 2,403$).
- **Gap & Simulation Logic:** Asserts accurate mathematical calculation of internal and circular time deltas.
- **Recommendation Traceability:** Asserts 100% population of all required explainability fields.

---

## 10. Limitations & Future Scope

### 10.1 System Limitations
1. **Supply-Side Scheduling:** All analytics reflect published timetables. On-time performance and dynamic traffic delays require integration of GTFS-Realtime (GTFS-RT) vehicle position feeds.
2. **Passenger Flow Blind Spots:** In the absence of Automated Passenger Counter (APC) data, route consolidation must be validated by field personnel to verify stand space and station crowding.

### 10.2 Future Development Roadmap
1. **GTFS-RT Live Calibration:** Stream real-time vehicle positions to calculate dynamic headway adherence and schedule reliability indices.
2. **Depot & Driver Rostering Integration:** Expand the optimization simulator to incorporate vehicle battery/fuel range and driver shift limits.
3. **Electric Bus Transition Planning:** Leverage route distance and stop frequency profiles to recommend optimal electric bus charging infrastructure.
