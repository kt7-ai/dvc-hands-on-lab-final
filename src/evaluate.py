"""Stage 3: Evaluate model.joblib on test.csv and write metrics/eval.json."""

import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score


def main() -> None:
    test_df = pd.read_csv("data/processed/test.csv")
    X_test = test_df.drop(columns=["churn"])
    y_test = test_df["churn"]

    model = joblib.load("models/model.joblib")
    proba = model.predict_proba(X_test)[:, 1]
    preds = (proba >= 0.5).astype(int)

    metrics = {
        "roc_auc": round(float(roc_auc_score(y_test, proba)), 4),
        "f1": round(float(f1_score(y_test, preds)), 4),
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "test_rows": int(len(test_df)),
    }

    Path("metrics").mkdir(parents=True, exist_ok=True)
    Path("metrics/eval.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"[evaluate] {json.dumps(metrics)}")


if __name__ == "__main__":
    main()
