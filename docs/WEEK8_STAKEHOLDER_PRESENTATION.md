# RouteRanker AI — Stakeholder Presentation
## AI-Powered Public Transit Route Optimization & Timetable Intelligence
**Executive Briefing & Technical Showcase — Week 8 Final Presentation Deck**

---

### Slide 1: Title & Executive Introduction
```
================================================================================
                                ROUTERANKER AI
            AI-Powered Public Transit Route Optimization & Timetable Intelligence
================================================================================
  Presenter: Senior ML Engineer & Software Architect
  Audience: Transit Authorities, Transport Planners, Academic Review Board
  Scope: Delhi NCR Transit Network (2,403 Corridors, 89,393 Trips, 10,559 Stops)
  Platform: Production Streamlit Transit Intelligence Engine
================================================================================
```
**Speaker Notes:**
Welcome, stakeholders and review committee. Today we present RouteRanker AI, an end-to-end machine learning and schedule optimization platform designed to eliminate public bus route redundancies and close severe timetable gaps using standard General Transit Feed Specification (GTFS) data.

---

### Slide 2: The Urban Transit Challenge
- **Fragmented Network Growth:** Decades of uncoordinated route additions across DTC and DIMTS led to duplicated corridors.
- **Corridor Redundancy:** Multiple bus lines service the exact same sequence of stops without synchronized headways, causing vehicle bunching and resource waste.
- **Midday Dead Windows:** Hundreds of routes feature 6- to 12-hour gaps between morning and evening trips, stranding potential off-peak riders.
- **Lack of Transparent Analytics:** Planners lack lightweight, automated software tools to audit supply-side timetables without commissioning expensive passenger surveys.

---

### Slide 3: Project Vision & Objectives
1. **Automate GTFS Quality Assurance:** 10-point programmatic validation suite for raw transit feeds.
2. **Discover Route Archetypes:** Unsupervised K-Means clustering ($k=2$) to distinguish urban local services from regional trunk lines.
3. **Classify Service Intensity:** 300-estimator Random Forest and XGBoost classifiers delivering 83.78% test accuracy.
4. **Identify Redundant Corridors:** Pairwise Jaccard similarity isolating 20 pairs with 100% identical stop sequences.
5. **Simulate Schedule Optimizations:** Deterministic what-if simulator delivering an empirical 43.95% reduction in maximum service gaps.
6. **Deliver an Executive UI:** A modern, dark-themed Streamlit dashboard for interactive planning and scenario analysis.

---

### Slide 4: Data Foundation — Delhi NCR GTFS Baseline
```
+-------------------------------------------------------------------------------+
|  METRIC                          |  VERIFIED BASELINE FIGURE                  |
+-------------------------------------------------------------------------------+
|  Transit Operating Agencies      |  2 (DTC: 1,225 routes | DIMTS: 1,178 routes)|
|  Total Analyzed Bus Routes       |  2,403 Distinct Corridors                  |
|  Total Scheduled Vehicle Trips   |  89,393 Trips in Feed                      |
|  Physical Bus Stops Audited      |  10,559 Geocoded Stops                     |
|  Stop Times Schedule Records     |  ~3.8 Million Event Rows                   |
|  Operational Service Calendar    |  7-Day Continuous Operation (service_id: 1)|
+-------------------------------------------------------------------------------+
```

---

### Slide 5: End-to-End System Architecture
```mermaid
flowchart LR
    A[GTFS Ingestion] --> B[Data Validation]
    B --> C[Feature Engineering]
    C --> D[K-Means Clustering]
    C --> E[RF / XGBoost ML]
    D & E --> F[Route Overlap Engine]
    F --> G[Timetable Gap Analysis]
    G --> H[What-If Simulator]
    H --> I[Streamlit Dashboard]
```
**Key Innovation:** True modular separation between training-time feature serialization and interactive sub-second inference at runtime.

---

### Slide 6: Engineering Behavioral Transit Features
From raw timestamps and stop sequences, we engineer actionable operational metrics:
- **`active_route_hours`:** Temporal span of route availability (1 to 24 hours).
- **`distinct_trips`:** Total daily scheduled journeys per corridor.
- **`average_trip_distance_km`:** Cumulative route length via Haversine geometry.
- **`average_stops_per_trip`:** Stop frequency and boarding friction indicator.
- **`max_trips_in_one_hour`:** Peak dispatch concentration.

---

### Slide 7: Unsupervised Archetype Discovery (K-Means)
```
  [ Cluster 0: Standard Urban Network ]
  * 2,049 Corridors (85.3%)
  * Average Distance: 22.94 km | Average Stops: 32.2
  * Primary Function: Dense intra-city service, neighborhood connectors

  [ Cluster 1: Extended Regional / Trunk Corridors ]
  * 354 Corridors (14.7%)
  * Average Distance: 27.52 km (+19.9%) | Average Stops: 37.8 (+17.4%)
  * Primary Function: High-capacity arterial links, inter-district trunk routes
```

---

### Slide 8: Supervised Machine Learning Performance
- **Target:** 3 Activity Tiers (`Higher scheduled activity`, `Middle range`, `Lower scheduled activity`).
- **Validation Test Set:** 481 held-out corridors (20% split).
- **Test Set Accuracy:** **83.78%**
- **Weighted F1-Score:** **0.8224**
- **Core Middle Range F1:** **0.8984** (Precision: 87.12% | Recall: 92.74%)
- **Lower Activity F1:** **0.7769** (Precision: 77.05% | Recall: 78.33%)

---

### Slide 9: What Truly Drives Route Frequency?
**Empirical Feature Importance Ranking:**
1. **`active_route_hours` (55.6% RF / 51.0% XGB):** The primary determinant of service classification is operating span, not geographic distance.
2. **`average_trip_distance_km` (23.7% RF / 10.0% XGB):** Secondary constraint reflecting vehicle cycle times.
3. **`average_stops_per_trip` (16.8% RF / 8.4% XGB):** Spatial stop density.
4. **`agency_id` (3.9% RF / 30.7% XGB):** Operator dispatch policy variation.

---

### Slide 10: Model Consensus & Edge Case Isolation
```
+-------------------------------------------------------------------------------+
|  CONSENSUS CLASSIFICATION        |  COUNT     |  PERCENTAGE                   |
+-------------------------------------------------------------------------------+
|  Models Agree (Consensus)        |  2,090     |  86.97%                       |
|  Models Disagree (Boundary Cases)|    313     |  13.03%                       |
+-------------------------------------------------------------------------------+
```
**Planner Value:** Rather than inspecting 2,403 routes manually, transit planners can prioritize the **313 edge-case routes** where non-linear boundary differences indicate unusual operational traits.

---

### Slide 11: Route Redundancy & Overlap Detection
- Screened **207,692 route pair combinations**.
- Discovered **20 identical route-pattern pairs (Jaccard Similarity = 1.0)** sharing 100% of their ordered stop sequence.
- **Top Case:** Route 962 & Route 1646 share **102 consecutive stops** across 380 minutes of overlapping operating span.
- **Strategic Recommendation:** Consolidate departures into a single coordinated timetable with staggered 15-minute headways.

---

### Slide 12: Timetable Intelligence & Gap Discovery
- **Severe Timetable Gaps:** **123 corridors** exhibit single internal gaps exceeding 4.0 hours (average: 7.69 hours).
- **Split-Window Commuters:** **214 corridors** operate exclusively in morning (05:00–09:00) and evening (16:00–20:00) peaks with zero midday departures.
- **Circular Overnight Gaps:** Tracked overnight continuity across midnight for 15 primary routes.

---

### Slide 13: The Optimization Scenario Simulator
```
[ Before Intervention ]
Existing Departures: 07:00:00, 19:36:00
Maximum Internal Gap: 12.60 Hours (756 Minutes)
                                      |
                       [ Simulated Insertion: 13:30:00 ]
                                      v
[ After Intervention ]
Updated Departures: 07:00:00, 13:30:00, 19:36:00
Maximum Internal Gap: 6.50 Hours (390 Minutes)
Net Service Gap Reduction: -6.10 Hours (-48.41% Dead Time)
```

---

### Slide 14: Empirical Benchmark Results (Week 6)
```
+-------------------------------------------------------------------------------+
|  OPTIMIZATION METRIC             |  BEFORE SIMULATION  |  AFTER SIMULATION    |
+-------------------------------------------------------------------------------+
|  High-Priority Routes Evaluated  |  123 corridors      |  123 corridors       |
|  Average Largest Internal Gap    |  7.69 Hours         |  4.31 Hours          |
|  Net Service Gap Reduction       |  —                  |  -3.38 Hours         |
|  Relative Headway Improvement    |  —                  |  -43.95% Reduction   |
+-------------------------------------------------------------------------------+
```

---

### Slide 15: Streamlit Executive Dashboard
- **11 Integrated Modules:** Overview, Executive KPIs, GTFS Uploader, Route Explorer, ML Intelligence, Clustering, Overlaps, Timetables, Simulator, Recommendations, and Docs.
- **Design Philosophy:** Dark-graphite aesthetic inspired by TransitLens and FlowParse with electric cyan accents and responsive Plotly visualizations.
- **Interactive Tools:** Real-time Random Forest inference calculator, multi-criteria filters, and one-click recommendation CSV export.

---

### Slide 16: Traceable Recommendation Center
Every generated recommendation enforces an auditable chain of custody:
1. **Route Identifier:** Exact route IDs and long names.
2. **Issue Detected:** Structural overlap or timetable gap description.
3. **Analytical Evidence:** Shared stop counts, Jaccard scores, gap hours.
4. **Suggested Action:** Stagger, interline, consolidate, or formalize split peak.
5. **Limitations & Governance:** Explicit reminder that boardings and depot constraints require field verification.

---

### Slide 17: Governance, Risks & Verification Protocol
- **No Fabricated Demand:** The system audits published timetable supply; it never invents passenger load factors.
- **Field Verification Gate:** Recommendations must be reviewed by terminal inspectors before altering driver shift rosters.
- **Depot Range Constraints:** Electric bus routes require battery range checks prior to timetable expansion.

---

### Slide 18: Strategic Roadmap & Deployment Next Steps
1. **Pilot Deployment:** Host on containerized cloud infrastructure (Streamlit Community Cloud / Cloud Run / Railway).
2. **GTFS-RT Streaming:** Integrate real-time vehicle positions to measure actual dynamic headway regularity.
3. **Agency Workshop:** Present identical-pattern candidate pairs to DTC and DIMTS scheduling directors for phase 1 route consolidation.
