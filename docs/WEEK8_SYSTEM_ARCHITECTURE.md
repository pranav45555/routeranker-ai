# RouteRanker AI — System Architecture Documentation
## End-to-End Technical Architecture & Data Flow Specifications
**Production Architecture Report — Week 8 Deliverable**

---

## 1. High-Level Architecture Overview

RouteRanker AI is designed as a decoupled, multi-layered transportation intelligence system that translates raw GTFS transit data into actionable schedule optimization recommendations. The system is partitioned into six distinct architectural layers:

```mermaid
graph TD
    subgraph 1. GTFS Data Ingestion Layer
        A1[GTFS ZIP Archive]
        A2[File Extractor & Buffer]
        A3[10-Point Transit Validator]
    end

    subgraph 2. Data Processing & Feature Engineering
        B1[Referential Integrity Auditor]
        B2[Haversine Distance Engine]
        B3[Temporal Span & Headway Aggregator]
        B4[Normalized Route Profile Generator]
    end

    subgraph 3. Machine Learning & Inference Engine
        C1[RobustScaler Preprocessor]
        C2[OneHotEncoder Agency Mapper]
        C3[Random Forest Classifier: 300 Trees]
        C4[XGBoost Gradient Boosting Model]
        C5[K-Means Route Clustering: k=2]
    end

    subgraph 4. Transit Intelligence & Gap Analytics
        D1[Jaccard Stop-Sequence Overlap Engine]
        D2[Internal Departure Gap Calculator]
        D3[Circular Midnight Gap Engine]
        D4[Split-Window Commuter Detector]
    end

    subgraph 5. What-If Optimization Simulation
        E1[Candidate Route Interline Selector]
        E2[Departure Insertion Simulator]
        E3[Headway Reduction Delta Calculator]
    end

    subgraph 6. Interactive Presentation & Delivery
        F1[Streamlit Multi-Page Executive App]
        F2[Plotly Interactive Visualizations]
        F3[Traceable Recommendation Exporter]
    end

    A1 --> A2 --> A3 --> B1 --> B2 & B3 --> B4
    B4 --> C1 & C2
    C1 --> C5
    C2 --> C3 & C4
    B4 & C3 & C4 & C5 --> D1 & D2 & D3 & D4
    D2 & D4 --> E1 --> E2 --> E3
    D1 & D2 & E3 & C3 & C4 & C5 --> F1 --> F2 & F3
```

---

## 2. Detailed Architectural Layers

### Layer 1: GTFS Data Ingestion Layer
- **Components:** `GTFSValidator` (`routeranker/data_loader.py`).
- **Functionality:** Accepts arbitrary public transit GTFS archives or reads pre-processed baseline datasets. Executes an automated 10-point audit verifying ZIP integrity, required file existence (`routes.txt`, `trips.txt`, `stops.txt`, `stop_times.txt`, `calendar.txt`), schema definitions, primary key uniqueness, foreign key relationships, and geographic coordinate bounding boxes.
- **Data Contract:** Produces a standardized dictionary of validated Pandas DataFrames or raises a structured validation failure report.

### Layer 2: Feature Engineering & Preprocessing Layer
- **Components:** Feature extraction pipeline (`route_features_final.csv`, `route_hour_features_week2.csv`).
- **Functionality:** Converts raw relational GTFS records into unified corridor-level operational feature vectors:
  - Temporal operating duration (`active_route_hours`).
  - Journey frequency (`distinct_trips`, `total_route_hour_trips`, `max_trips_in_one_hour`).
  - Spatial route complexity (`average_stops_per_trip`, `average_trip_distance_km`).
- **Data Contract:** Emits a 14-column tabular feature matrix (`route_features_final.csv`) for downstream modeling.

### Layer 3: Machine Learning & Inference Layer
- **Components:** `MLEngine` (`routeranker/ml_engine.py`), `random_forest_model.pkl`, `clustering_scaler.pkl`, `classification_encoder.pkl`, `xgboost_label_encoder.pkl`.
- **Functionality:**
  - **Training-Time Flow:** Normalized numeric attributes and one-hot encoded agency categories were used to train a 300-estimator Random Forest classifier, an XGBoost gradient-boosted classifier, and a 2-cluster K-Means model.
  - **Inference-Time Flow:** At runtime, the dashboard passes route features through the persisted encoder and model artifacts to produce real-time predictions, class confidence probabilities, and cluster assignments.

```mermaid
sequenceDiagram
    autonumber
    actor User as Transport Planner
    participant UI as Streamlit Dashboard
    participant ML as MLEngine
    participant Pre as Preprocessor / Encoder
    participant RF as Random Forest (300 Trees)

    User->>UI: Adjusts Active Hours, Stops, Distance, Agency
    UI->>ML: predict_rf_single(hours, stops, dist, agency)
    ML->>Pre: Transform agency via classification_encoder
    Pre-->>ML: One-hot encoded agency vector
    ML->>RF: Predict class & class probabilities
    RF-->>ML: "Middle range", 82.33% confidence
    ML-->>UI: Structured inference JSON
    UI-->>User: Renders prediction card & probability pills
```

### Layer 4: Route Intelligence & Gap Analytics Layer
- **Components:** `RouteAnalytics` (`routeranker/route_analytics.py`), `TimetableEngine` (`routeranker/timetable_engine.py`).
- **Functionality:**
  - Computes pairwise Jaccard similarity across 207,692 route combinations to isolate 100% identical stop sequences.
  - Computes internal departure intervals to flag 123 severe timetable gaps (>4 hours).
  - Identifies 214 split-window operating corridors with peak-only services separated by long midday pauses.

### Layer 5: Optimization Simulation Layer
- **Components:** `TimetableEngine.simulate_departure_addition` (`routeranker/timetable_engine.py`).
- **Functionality:** Ingests existing scheduled departure timestamps, inserts user-defined hypothetical trips, re-sorts timeline arrays, and dynamically calculates service gap reduction deltas, percentage improvements, and updated trip counts.

### Layer 6: Executive Presentation Layer
- **Components:** `app.py`, `routeranker/styles.py`.
- **Functionality:** High-performance, dark-mode Streamlit dashboard with responsive Plotly charts, executive KPI metrics, interactive filtering, and CSV export capabilities.

---

## 3. Training-Time vs Inference-Time Processing

| Architectural Dimension | Training-Time Phase (Weeks 1–6) | Inference-Time Phase (Weeks 7–8 / Production) |
|---|---|---|
| **Primary Execution Context** | Batch Python processing & model training scripts | Real-time Streamlit web runtime |
| **Input Data Scope** | Full Delhi GTFS relational database (~3.8M records) | Pre-aggregated route profiles + live user inputs |
| **Computation Focus** | Model optimization, cross-validation, grid search | Instant prediction, gap recalculation, interactive filtering |
| **Latency Requirement** | Minutes to hours (offline batch) | < 150 milliseconds (interactive UI responsiveness) |
| **State Management** | Disk serialization (`.pkl`, `.csv` artifacts) | Cached memory state (`@st.cache_data`) |
| **Error Handling** | Script termination & logging | Graceful UI warning banners & user feedback |

---

## 4. Deployment Architecture

```mermaid
graph LR
    subgraph Client Browser
        Browser[Modern Web Browser Chrome / Firefox / Safari]
    end

    subgraph Application Container
        Proxy[Streamlit Web Server Port 8501]
        Cache[In-Memory Data & Artifact Cache]
        Core[RouteRanker AI Core Engine]
    end

    subgraph Storage Layer
        GTFS_Store[GTFS Raw Data bus/]
        Artifact_Store[Trained Models & CSVs results/]
    end

    Browser <-->|HTTP / WebSockets| Proxy
    Proxy <--> Core
    Core <--> Cache
    Core --> Storage Layer
```

- **Containerization Target:** Standalone Docker container running Python 3.10-slim.
- **Port:** 8501 (Streamlit native protocol).
- **Communication Protocol:** HTTP for static asset delivery; persistent WebSocket connection for real-time widget reactivity and Plotly graph updates.
- **Resource Footprint:** 1 CPU core, 1.5–2.0 GB RAM for complete network cache.
