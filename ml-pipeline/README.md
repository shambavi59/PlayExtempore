# ML Pipeline (Offline Training & Evaluation)

Keep dataset downloads, feature extraction experiments, and XGBoost training **separate** from the live FastAPI backend.

## Recommended Public Datasets
1. **SpeechOcean762** — 5,000 English utterances annotated by 5 experts for *accuracy, fluency, prosody, and total* scores (great for acoustic + fluency feature training).
2. **ICNALE / ELLIPSE** — Spoken/written learner corpora useful for lexical diversity, grammar error density, and proficiency calibration.

## Workflow
1. Place raw datasets in `data/raw/` (gitignored).
2. Extract acoustic (`librosa`) + linguistic (`spaCy`) features into `data/processed/features.parquet`.
3. Run `python scripts/train_xgboost.py` to train and evaluate (`PCC`, `RMSE`) the `XGBRegressor` + `StandardScaler`.
4. Export `xgboost_proficiency.ubj` and `feature_scaler.joblib` to `../backend/app/ml_artifacts/`.
