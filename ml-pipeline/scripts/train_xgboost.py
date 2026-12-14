"""Offline XGBoost training script template for speaking proficiency scoring."""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import pearsonr
from sklearn.metrics import root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ARTIFACT_DIR = Path(__file__).resolve().parents[2] / "backend" / "app" / "ml_artifacts"

FEATURE_COLUMNS = [
    "words_per_minute",
    "articulation_rate",
    "pause_count",
    "pause_ratio",
    "pitch_std",
    "rms_std",
    "type_token_ratio",
    "grammar_error_rate",
]


def train(features_path: Path, target_col: str = "fluency_score") -> None:
    df = pd.read_parquet(features_path)
    X = df[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    y = df[target_col].to_numpy(dtype=np.float32)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    model = xgb.XGBRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=4,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
    )
    model.fit(X_train_scaled, y_train)

    preds = model.predict(X_test_scaled)
    pcc, _ = pearsonr(preds, y_test)
    rmse = root_mean_squared_error(y_test, preds)
    print(f"Validation PCC={pcc:.4f}, RMSE={rmse:.4f}")

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    model.save_model(ARTIFACT_DIR / "xgboost_proficiency.ubj")
    joblib.dump(scaler, ARTIFACT_DIR / "feature_scaler.joblib")


if __name__ == "__main__":
    print("Prepare data/processed/features.parquet first, then call train().")
