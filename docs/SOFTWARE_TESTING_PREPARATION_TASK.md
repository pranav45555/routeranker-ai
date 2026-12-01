# RouteRanker AI — Software Testing Preparation Report
## Comprehensive Testing Foundations, Project Test Matrix, and Failure Analysis
**Quality Assurance & Testing Discussion Guide**

---

## 1. Basics of Software Testing

### 1.1 The Software Testing Pyramid
Software testing ensures that code behaves reliably, meets requirements, and handles edge cases gracefully. The standard testing hierarchy is structured as a pyramid:

```text
               / \
              /   \
             / E2E \       <-- End-to-End / System Tests (Streamlit UI, user workflows)
            /-------\
           / Integr. \     <-- Integration Tests (Pipeline data handoffs, ML model + Encoders)
          /-----------\
         /    Unit     \   <-- Unit Tests (Pure functions: time parsing, Jaccard, Haversine)
        /---------------\
```

- **Unit Testing:** Tests individual functions in isolation (e.g. `TimetableEngine.time_to_minutes()`). Highly fast, deterministic, and localized.
- **Integration Testing:** Tests interactions between coupled components (e.g. passing encoded agency categorical vectors from `OneHotEncoder` into `RandomForestClassifier`).
- **System / End-to-End (E2E) Testing:** Tests complete application workflows from the user's perspective (e.g. uploading a GTFS archive and verifying that KPI cards update).
- **Regression Testing:** Re-running test suites after bug fixes or refactoring to guarantee existing functionality remains intact.

### 1.2 Testing Methodologies
- **Black-Box Testing:** Testing strictly based on specifications and input/output contracts without inspecting internal source code (e.g. feeding malformed ZIP files to `GTFSValidator`).
- **White-Box Testing:** Testing based on internal logic, branch coverage, and code paths (e.g. asserting that `if largest_before_hrs > 0` branch handles zero-division).
- **Gray-Box Testing:** A hybrid approach commonly applied to ML pipelines where the tester understands data schemas and model architecture but validates inputs/outputs against statistical expectations.

### 1.3 Verification vs. Validation (V&V)
- **Verification ("Are we building the product right?"):** Automated checks ensuring that code conforms to specifications, has 0 syntax errors, and enforces type/schema integrity.
- **Validation ("Did we build the right product?"):** Confirming that schedule gap reductions, cluster profiles, and recommendations meet the actual operational needs of transit planners.

---

## 2. Understanding Testing Tools in Our Stack

| Testing Tool / Library | Role & Purpose | Application in RouteRanker AI |
|---|---|---|
| **`pytest`** | Python test runner & assertion framework | Discovers and executes all test suites (`test_*.py`), captures warnings, and formats failure tracebacks. |
| **`unittest.mock`** | Mocking & test doubles | Creates in-memory synthetic ZIP files (`io.BytesIO`) to simulate corrupted GTFS uploads without disk I/O. |
| **`pytest-cov` / `coverage`** | Code coverage measurement | Measures branch and line execution percentages across the core `routeranker/` package. |
| **Data Quality Validators** | Schema assertion & referential integrity | Custom `GTFSValidator` checking primary keys, foreign keys, and geographic bounding boxes. |

---

## 3. Project Module Review & Identified Test Scenarios

Across the RouteRanker AI codebase, five distinct modules require systematic testing:

```mermaid
graph TD
    M1[Module 1: GTFS Ingestion & Validator] --> S1[Scenario: Missing files, null keys, corrupt coordinates]
    M2[Module 2: ML Inference Engine] --> S2[Scenario: Real-time prediction, probability bounds, class balance]
    M3[Module 3: Timetable & Gap Engine] --> S3[Scenario: Consecutive time deltas, circular gaps, single-trip edges]
    M4[Module 4: What-If Scenario Simulator] --> S4[Scenario: Adding duplicate departure, dead time reduction, timeline sorting]
    M5[Module 5: Recommendation Engine] --> S5[Scenario: Traceability fields population, CSV formatting]
```

---

## 4. Prepared Test Cases (5 Detailed Test Cases)

### Test Case 1: GTFS Ingestion — Missing Mandatory Table Detection
- **Test ID:** `TC-ING-01`
- **Module:** `GTFSValidator` (`routeranker/data_loader.py`)
- **Objective:** Verify that uploading an archive missing critical tables (e.g., missing `trips.txt` or `stop_times.txt`) is rejected gracefully.
- **Preconditions:** Validator initialized; temporary archive buffer created.
- **Test Input:** A synthetic ZIP archive containing only `routes.txt`.
- **Execution Steps:**
  1. Construct in-memory ZIP buffer with only `routes.txt`.
  2. Invoke `GTFSValidator.validate_gtfs_zip(mock_file)`.
  3. Inspect returned validation dictionary.
- **Expected Result:** `report["valid"] == False`, `report["errors"]` contains `"Missing required files"`.
- **Actual Verified Result:** `valid=False`, missing files flagged: `['trips.txt', 'stop_times.txt', 'stops.txt', 'calendar.txt']`.
- **Status:** **PASS** (Covered in `test_gtfs_validator_missing_files`).

---

### Test Case 2: Machine Learning — Real-Time Inference & Probability Coherence
- **Test ID:** `TC-ML-01`
- **Module:** `MLEngine` (`routeranker/ml_engine.py`)
- **Objective:** Verify that live Random Forest inference accepts operational features and outputs a valid class with coherent probabilities.
- **Preconditions:** `random_forest_model.pkl` and `classification_encoder.pkl` loaded into memory.
- **Test Input:** `active_hours=14.0`, `avg_stops=32.0`, `avg_dist=22.5`, `agency='DTC'`.
- **Execution Steps:**
  1. Call `MLEngine.predict_rf_single(14.0, 32.0, 22.5, 'DTC')`.
  2. Verify predicted class exists in `['Higher scheduled activity', 'Middle range', 'Lower scheduled activity']`.
  3. Verify confidence is between 0% and 100%.
  4. Verify sum of probabilities across the 3 classes equals $100\% \pm 0.1\%$.
- **Expected Result:** Valid classification label returned with probabilities summing to 100%.
- **Actual Verified Result:** Predicted `"Middle range"`, confidence: `82.33%`, probabilities: Higher: 17.0%, Middle: 82.33%, Lower: 0.67%.
- **Status:** **PASS** (Covered in `test_ml_inference_single`).

---

### Test Case 3: Timetable Intelligence — Headway Gap Calculation with Edge Delays
- **Test ID:** `TC-TIME-01`
- **Module:** `TimetableEngine` (`routeranker/timetable_engine.py`)
- **Objective:** Verify accurate mathematical calculation of internal gaps and circular overnight gaps.
- **Preconditions:** Departure timestamps formatted as `HH:MM:SS`.
- **Test Input:** `departures = ['06:00:00', '09:30:00', '18:00:00']`.
- **Execution Steps:**
  1. Pass departures list to `TimetableEngine.analyze_departures()`.
  2. Calculate consecutive deltas: $(09:30 - 06:00) = 210\text{ min} = 3.5\text{ hrs}$; $(18:00 - 09:30) = 510\text{ min} = 8.5\text{ hrs}$.
  3. Calculate circular overnight delta: $(24:00 - 18:00) + 06:00 = 12.0\text{ hrs} = 720\text{ min}$.
- **Expected Result:** `largest_internal_gap_min == 510.0`, `circular_gap_min == 720.0`.
- **Actual Verified Result:** Returned `largest_internal_gap_min = 510.0` (8.5 hrs), `circular_gap_min = 720.0` (12.0 hrs).
- **Status:** **PASS** (Covered in `test_timetable_gap_analysis`).

---

### Test Case 4: Optimization Simulation — Service Gap Reduction Proof
- **Test ID:** `TC-SIM-01`
- **Module:** `TimetableEngine` (`routeranker/timetable_engine.py`)
- **Objective:** Verify that adding a departure strictly reduces the maximum internal gap and calculates accurate percentage improvement.
- **Preconditions:** Candidate route with existing gap identified.
- **Test Input:** Existing departures: `['07:00:00', '19:36:00']` (Gap: 12.60 hrs); Proposed: `13:30:00`.
- **Execution Steps:**
  1. Call `TimetableEngine.simulate_departure_addition(existing, '13:30:00')`.
  2. Assert `trips_after == trips_before + 1`.
  3. Assert `largest_gap_after_hrs < largest_gap_before_hrs`.
  4. Assert `reduction_percentage == ((12.6 - 6.5) / 12.6) * 100 == 48.41%`.
- **Expected Result:** New largest gap equals 6.50 hours; reduction percentage equals 48.41%.
- **Actual Verified Result:** Pre-gap: 12.6 hrs, Post-gap: 6.5 hrs, Reduction: 6.1 hrs (48.41%).
- **Status:** **PASS** (Covered in `test_simulation_optimization_reduction`).

---

### Test Case 5: Recommendation Engine — 100% Traceability Field Population
- **Test ID:** `TC-REC-01`
- **Module:** `RecommendationEngine` (`routeranker/recommender.py`)
- **Objective:** Guarantee that all generated recommendations contain the complete 10-point audit trail without missing or null attributes.
- **Preconditions:** Baseline datasets loaded.
- **Test Input:** Complete `data` dictionary loaded via `DataLoader`.
- **Execution Steps:**
  1. Invoke `RecommendationEngine.generate_all_recommendations(data)`.
  2. Verify output is a non-empty DataFrame.
  3. Verify presence of all 10 mandatory fields: `rec_id`, `category`, `route_identifier`, `issue_detected`, `supporting_evidence`, `model_output`, `suggested_action`, `rationale`, `limitations`, `manual_validation`.
  4. Assert `recs_df.isnull().sum().sum() == 0`.
- **Expected Result:** 30+ recommendations generated with zero null values across all required fields.
- **Actual Verified Result:** 36 recommendations generated, 0 nulls across all 10 fields.
- **Status:** **PASS** (Covered in `test_recommendation_generation_traceability`).

---

## 5. Identified Bugs & Failure Scenarios (Deep-Dive Analysis)

### 🔴 Failure Scenario 1: Tabular Schema Inconsistency (`KeyError` on Column Access)
- **Description:** Attempting to index a DataFrame using assumed column names rather than verified schema definitions.
- **Manifestation in RouteRanker AI:**
  Earlier, `app.py` attempted to display `hp_gaps[["distinct_trips", "maximum_gap_min"]]`. However, the Week 6 summary CSV had saved these attributes as `scheduled_trips` and `largest_internal_gap_hours`. This resulted in a runtime `KeyError`.
- **Root Cause:** In tabular data science pipelines, upstream scripts frequently rename columns during feature aggregation (e.g. from `maximum_gap_min` to `largest_internal_gap_hours`). If the presentation layer tightly couples to assumed column strings, schema drift triggers an application crash.
- **Defensive Mitigation Applied:**
  ```python
  # Dynamic schema resolution with fallback
  preferred_cols = [
      "route_id", "route_long_name", "scheduled_trips", "first_departure", 
      "last_departure", "largest_internal_gap_hours", "number_of_gaps_over_4h", "departure_times"
  ]
  g_cols = [c for c in preferred_cols if c in hp_gaps.columns]
  if not g_cols:
      g_cols = list(hp_gaps.columns)
  st.dataframe(hp_gaps[g_cols])
  ```

---

### 🔴 Failure Scenario 2: Midnight Wrap-Around Discontinuity (Circular Gap Edge Case)
- **Description:** Trips that cross midnight or GTFS feeds using extended hours (e.g., `24:15:00` or `25:30:00` for post-midnight late runs) cause arithmetic overflow or negative gap values.
- **Manifestation:**
  If a bus departs at `23:45:00` and the next trip departs at `00:30:00` (next day), a naive subtraction `(00:30 - 23:45)` yields a negative interval ($-1,395\text{ minutes}$), corrupting timetable gap analysis.
- **Root Cause:** Standard clock representations reset at 24:00:00, whereas transit operations are circular and continuous.
- **Defensive Mitigation Applied:**
  Implemented explicit circular modulo arithmetic:
  ```python
  # Circular gap across midnight:
  # Time from last trip to 24:00: (1440 - last_dep_minutes)
  # Plus time from 00:00 to first trip: first_dep_minutes
  circular_gap = (24 * 60 - sorted_mins[-1]) + sorted_mins[0]
  ```

---

### 🔴 Failure Scenario 3: Single-Trip Corridor Division by Zero
- **Description:** Many transit routes in municipal feeds (e.g. school runs, factory specials) operate only **1 scheduled trip per day**.
- **Manifestation:**
  Calculating average internal headway requires dividing total operating span by $(N - 1)$ intervals. When $N = 1$, $(N - 1) = 0$, triggering a `ZeroDivisionError`.
- **Defensive Mitigation Applied:**
  Implemented guard clauses in `TimetableEngine.analyze_departures()`:
  ```python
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
  ```
