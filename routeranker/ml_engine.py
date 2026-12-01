"""
Machine Learning engine for RouteRanker AI.
Integrates Random Forest, XGBoost prediction logic, K-Means clustering, and model validation.
"""

import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from routeranker.config import RESULTS_DIR, RF_EVALUATION

class MLEngine:
    """Core ML inference and evaluation engine."""

    _rf_model = None
    _scaler = None
    _encoder = None
    _xgb_encoder = None
    _config = None

    @classmethod
    def load_artifacts(cls):
        """Loads scikit-learn models and preprocessing scalers/encoders."""
        if cls._rf_model is None:
            rf_path = RESULTS_DIR / "random_forest_model.pkl"
            if rf_path.exists():
                try:
                    cls._rf_model = joblib.load(rf_path)
                except Exception as e:
                    print(f"Error loading RF model: {e}")

        if cls._scaler is None:
            sc_path = RESULTS_DIR / "clustering_scaler.pkl"
            if sc_path.exists():
                try:
                    cls._scaler = joblib.load(sc_path)
                except Exception as e:
                    print(f"Error loading scaler: {e}")

        if cls._encoder is None:
            enc_path = RESULTS_DIR / "classification_encoder.pkl"
            if enc_path.exists():
                try:
                    cls._encoder = joblib.load(enc_path)
                except Exception as e:
                    print(f"Error loading encoder: {e}")

        if cls._xgb_encoder is None:
            xgb_path = RESULTS_DIR / "xgboost_label_encoder.pkl"
            if xgb_path.exists():
                try:
                    cls._xgb_encoder = joblib.load(xgb_path)
                except Exception as e:
                    print(f"Error loading xgb encoder: {e}")

        if cls._config is None:
            cfg_path = RESULTS_DIR / "preprocessing_config.pkl"
            if cfg_path.exists():
                try:
                    cls._config = joblib.load(cfg_path)
                except Exception as e:
                    print(f"Error loading config: {e}")

    @classmethod
    def predict_rf_single(cls, active_hours: float, avg_stops: float, avg_dist: float, agency: str) -> dict:
        """
        Runs real-time inference using the trained 300-estimator Random Forest model.
        Returns predicted label, confidence probabilities, and feature values.
        """
        cls.load_artifacts()
        if cls._rf_model is None or cls._encoder is None:
            return {"error": "Model artifacts not initialized"}

        try:
            # Agency encoding
            agency_clean = str(agency).strip().upper()
            if agency_clean not in ["DIMTS", "DTC"]:
                agency_clean = "DTC" # default fallback

            agency_df = pd.DataFrame([{"agency_id": agency_clean}])
            agency_encoded = cls._encoder.transform(agency_df)
            
            # Numeric features: active_route_hours, average_stops_per_trip, average_trip_distance_km
            num_vals = np.array([[float(active_hours), float(avg_stops), float(avg_dist)]])
            
            # Combine into DataFrame with matching feature names
            feat_names = list(getattr(cls._rf_model, "feature_names_in_", [
                "active_route_hours", "average_stops_per_trip", "average_trip_distance_km",
                "agency_id_DIMTS", "agency_id_DTC"
            ]))
            x_raw = np.hstack([num_vals, agency_encoded])
            x_input = pd.DataFrame(x_raw, columns=feat_names)
            
            # Predict
            pred_class = cls._rf_model.predict(x_input)[0]
            probas = cls._rf_model.predict_proba(x_input)[0]
            classes = cls._rf_model.classes_
            
            prob_dict = {cls_name: round(float(prob) * 100, 2) for cls_name, prob in zip(classes, probas)}
            
            return {
                "prediction": str(pred_class),
                "confidence": round(float(np.max(probas)) * 100, 2),
                "probabilities": prob_dict,
                "input_features": {
                    "active_route_hours": active_hours,
                    "average_stops_per_trip": avg_stops,
                    "average_trip_distance_km": avg_dist,
                    "agency_id": agency_clean
                }
            }
        except Exception as e:
            return {"error": str(e)}

    @classmethod
    def get_feature_importances(cls) -> pd.DataFrame:
        """Returns consolidated feature importance comparison between RF and XGBoost."""
        rf_fi_path = RESULTS_DIR / "random_forest_feature_importance.csv"
        xgb_fi_path = RESULTS_DIR / "xgboost_feature_importance.csv"

        df_rf = pd.read_csv(rf_fi_path) if rf_fi_path.exists() else pd.DataFrame()
        df_xgb = pd.read_csv(xgb_fi_path) if xgb_fi_path.exists() else pd.DataFrame()

        if not df_rf.empty and not df_xgb.empty:
            merged = pd.merge(
                df_rf.rename(columns={"importance": "random_forest_importance"}),
                df_xgb.rename(columns={"importance": "xgboost_importance"}),
                on="feature",
                how="outer"
            ).fillna(0)
            return merged.sort_values(by="random_forest_importance", ascending=False)
        return df_rf

    @classmethod
    def get_validation_confusion_matrix(cls) -> dict:
        """Computes confusion matrix from the actual validation test split (481 samples)."""
        y_val_path = RESULTS_DIR / "y_validation.csv"
        rf_pred_path = RESULTS_DIR / "random_forest_predictions.csv"
        xgb_pred_path = RESULTS_DIR / "xgboost_predictions.csv"

        if rf_pred_path.exists() and xgb_pred_path.exists():
            rf_df = pd.read_csv(rf_pred_path)
            xgb_df = pd.read_csv(xgb_pred_path)
            
            # Confusion matrix for Random Forest
            rf_matrix = pd.crosstab(rf_df['actual'], rf_df['predicted'], rownames=['Actual'], colnames=['Predicted'])
            xgb_matrix = pd.crosstab(xgb_df['actual'], xgb_df['predicted'], rownames=['Actual'], colnames=['Predicted'])
            
            return {
                "rf_matrix": rf_matrix,
                "xgb_matrix": xgb_matrix,
                "total_val_samples": len(rf_df),
                "rf_report": pd.read_csv(RESULTS_DIR / "random_forest_classification_report.csv")
            }
        return {}
