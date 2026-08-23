import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from feature_engineering import build_time_features, get_model_features


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "hour.csv"
MODEL_DIR = ROOT / "models"
ARTIFACT_DIR = ROOT / "artifacts"

MODEL_DIR.mkdir(exist_ok=True)
ARTIFACT_DIR.mkdir(exist_ok=True)


def train():
    print("Loading dataset...")
    df = pd.read_csv(DATA_PATH)

    print("Building features...")
    df = build_time_features(df)

    features = get_model_features()

    # Remove rows where lag/rolling features are unavailable
    df = df.dropna(subset=features + ["cnt"]).copy()

    # Time-aware split: never randomly shuffle time-series data
    split_index = int(len(df) * 0.8)

    train_df = df.iloc[:split_index]
    test_df = df.iloc[split_index:]

    X_train = train_df[features]
    y_train = train_df["cnt"]

    X_test = test_df[features]
    y_test = test_df["cnt"]

    print(f"Training rows: {len(X_train)}")
    print(f"Testing rows:  {len(X_test)}")

    models = {
        "random_forest": RandomForestRegressor(
            n_estimators=250,
            max_depth=18,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ),
        "gradient_boosting": GradientBoostingRegressor(
            n_estimators=250,
            learning_rate=0.05,
            max_depth=5,
            loss="huber",
            random_state=42,
        ),
    }

    results = {}

    for name, model in models.items():
        print(f"\nTraining {name}...")

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        mae = mean_absolute_error(y_test, predictions)
        rmse = mean_squared_error(y_test, predictions) ** 0.5
        r2 = r2_score(y_test, predictions)

        results[name] = {
            "MAE": round(float(mae), 3),
            "RMSE": round(float(rmse), 3),
            "R2": round(float(r2), 4),
        }

        print(f"MAE : {mae:.3f}")
        print(f"RMSE: {rmse:.3f}")
        print(f"R2  : {r2:.4f}")

    # Select model with lowest MAE
    best_model_name = min(
        results,
        key=lambda name: results[name]["MAE"]
    )

    best_model = models[best_model_name]

    print(f"\nBest model: {best_model_name}")

    # Save best model
    model_path = MODEL_DIR / "bike_demand_model.joblib"
    joblib.dump(best_model, model_path)

    # Save feature list
    with open(MODEL_DIR / "feature_names.json", "w") as f:
        json.dump(features, f, indent=2)

    # Save metrics
    with open(ARTIFACT_DIR / "model_metrics.json", "w") as f:
        json.dump(
            {
                "best_model": best_model_name,
                "results": results,
                "train_rows": len(train_df),
                "test_rows": len(test_df),
            },
            f,
            indent=2,
        )

    print(f"\nModel saved to: {model_path}")
    print("Training complete.")


if __name__ == "__main__":
    train()