# RouteRanker AI — Public Transit Route Optimization & Timetable Intelligence
### AI-Powered Schedule Analytics, Corridor Redundancy Detection, and Timetable Gap Optimization
**Weeks 7 & 8 Final Production Release**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Build: Passed](https://img.shields.io/badge/Tests-9%20Passed-brightgreen.svg)]()
[![Model Accuracy](https://img.shields.io/badge/Random%20Forest%20Accuracy-83.78%25-cyan.svg)]()

---

## 📌 Project Overview

**RouteRanker AI** is a comprehensive, production-grade transit intelligence and route optimization platform. By analyzing General Transit Feed Specification (GTFS) data, it empowers transport planners and municipal authorities to:
- Audit transit feeds through an automated **10-point data quality suite**.
- Uncover transit corridors with **identical stop sequences (100% shared stops)** for interlining or consolidation.
- Detect **severe midday service gaps (>4 hours)** and split-window commuter patterns.
- Group 2,403 transit corridors into operational archetypes via **K-Means clustering**.
- Classify service intensity tiers with **83.78% accuracy** using ensemble Random Forest and XGBoost models.
- Simulate what-if single-departure insertions that achieve an empirical **43.95% reduction in dead waiting windows**.
- Inspect, filter, and export **transparent, evidence-backed recommendations**.

The application features a sleek dark-themed operations dashboard inspired by modern transportation analytics interfaces (TransitLens, FlowParse, and Surpluss).

---

## 📂 Repository Architecture

```text
p:\Ai-router Rank/
├── app.py                              # Main Streamlit Dashboard Application
├── requirements.txt                    # Production Python dependencies
├── README.md                           # Master project guide & documentation index
├── bus/                                # Delhi GTFS source files (routes, trips, stops, etc.)
│   ├── routes.txt
│   ├── trips.txt
│   ├── stops.txt
│   ├── stop_times.txt
│   └── calendar.txt
├── results/                            # Preprocessed datasets, models, and analytical CSVs
│   ├── random_forest_model.pkl         # Trained 300-estimator Random Forest classifier
│   ├── clustering_scaler.pkl          # RobustScaler for K-Means clustering
│   ├── classification_encoder.pkl     # OneHotEncoder for agency categories
│   ├── route_features_final.csv       # Unified route feature matrix (2,403 corridors)
│   ├── week6_combined_route_analysis.csv
│   ├── identical_route_pattern_candidates.csv
│   └── week6_high_priority_timetable_candidates.csv
├── routeranker/                        # Core modular Python library
│   ├── __init__.py
│   ├── config.py                       # Theme palette, baseline constants, and paths
│   ├── styles.py                       # Custom dark CSS (TransitLens / FlowParse theme)
│   ├── data_loader.py                  # Cached data loader and 10-point GTFS validator
│   ├── ml_engine.py                    # Random Forest inference, feature importance & evaluation
│   ├── route_analytics.py              # Multi-parameter route filtering and cluster summary
│   ├── timetable_engine.py             # Gap analysis, circular intervals, and what-if simulation
│   └── recommender.py                  # Traceable, evidence-backed recommendation generator
├── tests/                              # Automated test suites
│   └── test_routeranker.py             # 9 automated unit and integration tests (100% pass)
└── docs/                               # Comprehensive Technical Documentation
    ├── WEEK7_TECHNICAL_DOCUMENTATION.md
    ├── WEEK8_SYSTEM_ARCHITECTURE.md
    ├── WEEK8_MODEL_OUTCOMES_AND_OPTIMIZATION_RESULTS.md
    ├── WEEK8_STAKEHOLDER_PRESENTATION.md
    ├── WEEK8_DEPLOYMENT_RECOMMENDATIONS.md
    └── TESTING_AND_VALIDATION_REPORT.md
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
Ensure Python 3.10 or higher is installed:
```bash
python --version
```

### 2. Installation
Clone the repository and install the verified dependencies:
```bash
git clone https://github.com/organization/routeranker-ai.git
cd routeranker-ai

python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Launch Dashboard
Start the production Streamlit application:
```bash
streamlit run app.py
```
The application will open automatically in your browser at `http://localhost:8501`.

---

## 🧪 Automated Testing & Validation

Execute the full automated test suite:
```bash
python -m pytest tests/test_routeranker.py -v
```
All 9 test suites validate data loading, GTFS schema validation, real-time ML inference, K-Means clustering, timetable gap recalculation, and recommendation traceability.

---

## 📊 Key Verified Benchmarks

| Milestone & Metric | Verified Result | Data Source |
|---|:---:|---|
| **Delhi Transit Corridors** | **2,403 routes** | `routes.txt` |
| **Scheduled Vehicle Trips** | **89,393 trips** | `trips.txt` |
| **Physical Bus Stops** | **10,559 stops** | `stops.txt` |
| **Operating Agencies** | **DTC (1,225) & DIMTS (1,178)** | `agency_summary_week2.csv` |
| **Random Forest Test Accuracy** | **83.78%** | `random_forest_classification_report.csv` |
| **Weighted F1-Score** | **0.8224** | `random_forest_classification_report.csv` |
| **Model Consensus Rate** | **86.97% (2,090 routes agree)** | `week6_combined_route_analysis.csv` |
| **Identical Route-Pattern Pairs** | **20 pairs (100% shared stops)** | `identical_route_pattern_candidates.csv` |
| **Severe Midday Gap Corridors** | **123 routes (>4h gap)** | `week6_high_priority_timetable_candidates.csv` |
| **Simulated Service Gap Reduction**| **-43.95% (-3.38 hours avg)** | `week6_before_after_scenario_comparison.csv` |

---

## 📚 Technical Documentation Index

For detailed technical analysis and academic reviews, refer to the `docs/` directory:
- [Week 7 Technical Documentation](file:///p:/Ai-router%20Rank/docs/WEEK7_TECHNICAL_DOCUMENTATION.md)
- [Week 8 System Architecture & Mermaid Diagrams](file:///p:/Ai-router%20Rank/docs/WEEK8_SYSTEM_ARCHITECTURE.md)
- [Week 8 Model Outcomes & Results Report](file:///p:/Ai-router%20Rank/docs/WEEK8_MODEL_OUTCOMES_AND_OPTIMIZATION_RESULTS.md)
- [Week 8 Stakeholder Presentation Deck](file:///p:/Ai-router%20Rank/docs/WEEK8_STAKEHOLDER_PRESENTATION.md)
- [Week 8 Production Deployment Guide](file:///p:/Ai-router%20Rank/docs/WEEK8_DEPLOYMENT_RECOMMENDATIONS.md)
- [Automated Testing & Validation Report](file:///p:/Ai-router%20Rank/docs/TESTING_AND_VALIDATION_REPORT.md)

---

## 📄 License
This project is licensed under the MIT License — see the LICENSE file for details.
