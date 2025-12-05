"""
backend/ml_models.py

Notes:
 - This module depends on `scikit-learn` and `joblib` at runtime for training and model persistence.
 - If you see LSP/Pylance errors like "Import scikit-learn could not be resolved", install the
     Python requirements in your active interpreter:

    python -m venv .venv
    ./.venv/Scripts/Activate.ps1
     pip install -r requirements.txt

 - At runtime the module uses fallback logic if `joblib` or `scikit-learn` are missing to avoid crashes in editors.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false

import numpy as np
from typing import Dict, List, TYPE_CHECKING
import os

# Optional deep-learning / ML libs. Wrap imports so the file can be imported
# in environments where scikit-learn or joblib is not installed for tooling
# (e.g., Pylance, or CI without extra deps). If not available, functions
# will raise a clear error or no-op as appropriate.
try:
    # Pyright/Pylance may not find binary wheel sources for compiled packages (sklearn).
    # If you're still seeing warnings, install the packages in your active interpreter
    # or use the VS Code Python extension to set the correct Python interpreter.
    from sklearn.ensemble import IsolationForest  # type: ignore[reportMissingModuleSource]
    from sklearn.preprocessing import StandardScaler  # type: ignore[reportMissingModuleSource]
    SKLEARN_AVAILABLE = True
except Exception:
    IsolationForest = None  # noqa: N806
    StandardScaler = None
    SKLEARN_AVAILABLE = False

try:
    import joblib  # type: ignore[reportMissingImports]
    JOBLIB_AVAILABLE = True
except Exception:
    joblib = None
    JOBLIB_AVAILABLE = False

if TYPE_CHECKING:
    # Provide type info to static type checkers / editors when packages are present
    try:  # pragma: no cover - type checking only
        from sklearn.ensemble import IsolationForest  # type: ignore
        from sklearn.preprocessing import StandardScaler  # type: ignore
    except Exception:
        pass

class AnomalyDetector:
    """Isolation Forest-based anomaly detection"""
    
    def __init__(self):
        if SKLEARN_AVAILABLE and IsolationForest is not None and StandardScaler is not None:
            self.model = IsolationForest(
                contamination=0.1,
                random_state=42,
                n_estimators=100,
            )
            self.scaler = StandardScaler()
        else:
            # Keep a safe stub; methods will guard against use
            self.model = None
            self.scaler = None
        self.is_trained = False
        self.feature_names = None
        self.load_model()
    
    def train(self, X: np.ndarray):
        """Train on normal behavior samples"""
        if not SKLEARN_AVAILABLE:
            raise RuntimeError("Training requires scikit-learn; please install scikit-learn in your environment.")
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)
        self.is_trained = True
        self.save_model()
    
    def detect(self, features: Dict) -> float:
        """Detect anomaly in feature vector. Returns 0-1 score"""
        
        # Convert dict to array
        X = self._dict_to_array(features)
        
        if not SKLEARN_AVAILABLE or not self.is_trained or X.shape[1] == 0:
            return 0.0
        
        try:
            X_scaled = self.scaler.transform(X)
            # Isolation Forest returns -1 for anomaly, 1 for normal
            prediction = self.model.predict(X_scaled)[0]
            
            # Get anomaly score (-1 to 1, convert to 0-1)
            anomaly_score = self.model.score_samples(X_scaled)[0]
            normalized_score = (1 - anomaly_score) / 2  # Normalize to 0-1
            
            return max(0, min(1, normalized_score))
        except:
            return 0.0
    
    def _dict_to_array(self, features: Dict) -> np.ndarray:
        """Convert feature dict to numpy array"""
        if isinstance(features, dict):
            feature_list = [
                features.get("mouse_velocity_mean", 0),
                features.get("mouse_velocity_std", 0),
                features.get("mouse_pause_ratio", 0),
                features.get("keystroke_dwell_mean", 0),
                features.get("keystroke_dwell_std", 0),
                features.get("keystroke_flight_mean", 0),
                features.get("keystroke_rhythm_variance", 0),
                features.get("keystroke_wpm", 0),
                features.get("window_switches", 0),
                features.get("out_of_focus_ratio", 0),
            ]
            return np.array([feature_list])
        return np.array([[0] * 10])
    
    def save_model(self):
        """Save trained model to disk"""
        os.makedirs("models", exist_ok=True)
        if not JOBLIB_AVAILABLE:
            # If joblib isn't installed, fallback to a simple pickle as a final attempt
            import pickle
            with open("models/anomaly_detector.pkl", "wb") as f:
                pickle.dump(self.model, f)
            with open("models/scaler.pkl", "wb") as f:
                pickle.dump(self.scaler, f)
            return
        joblib.dump(self.model, "models/anomaly_detector.pkl")
        joblib.dump(self.scaler, "models/scaler.pkl")
    
    def load_model(self):
        """Load pre-trained model if available"""
        try:
            if os.path.exists("models/anomaly_detector.pkl"):
                if JOBLIB_AVAILABLE:
                    self.model = joblib.load("models/anomaly_detector.pkl")
                    self.scaler = joblib.load("models/scaler.pkl")
                else:
                    import pickle
                    with open("models/anomaly_detector.pkl", "rb") as f:
                        self.model = pickle.load(f)
                    with open("models/scaler.pkl", "rb") as f:
                        self.scaler = pickle.load(f)
                self.is_trained = True
        except:
            pass


class RiskScorer:
    """Calculate risk score from multiple signals"""
    
    def __init__(self):
        self.weights = {
            "anomaly": 0.5,
            "baseline_deviation": 0.3,
            "window_switching": 0.2
        }
    
    def calculate_risk(
        self,
        anomaly_score: float,
        baseline_deviation: float,
        window_switches: int,
        expected_switches: int = 2
    ) -> float:
        """
        Calculate final risk score 0-100
        
        Args:
            anomaly_score: 0-1 from ML model
            baseline_deviation: 0-1 deviation from user baseline
            window_switches: number of switches in window
            expected_switches: expected switches per minute
        """
        
        # Normalize window switches (0-1)
        switch_score = min(window_switches / max(expected_switches, 1), 1.0)
        
        # Weighted combination
        risk = (
            self.weights["anomaly"] * anomaly_score +
            self.weights["baseline_deviation"] * baseline_deviation +
            self.weights["window_switching"] * switch_score
        )
        
        # Scale to 0-100
        return int(min(max(risk * 100, 0), 100))
    
    def get_risk_level(self, risk_score: int) -> str:
        """Get human-readable risk level"""
        if risk_score < 20:
            return "LOW"
        elif risk_score < 50:
            return "MEDIUM"
        elif risk_score < 70:
            return "HIGH"
        else:
            return "CRITICAL"
