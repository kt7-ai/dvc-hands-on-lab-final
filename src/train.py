"""Stage 2: Train a churn classifier on train.csv and save model.joblib."""

from pathlib import Path
import joblib
import pandas as pd
import yaml
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def main() -> None:
    params = yaml.safe_load(Path("params.yaml").read_text(encoding="utf-8"))["train"]
    train_df = pd.read_csv("data/processed/train.csv")

    X_train = train_df.drop(columns=["churn"])
    y_train = train_df["churn"]

    pre = ColumnTransformer(
        [
            ("num", StandardScaler(), ["tenure_months", "monthly_charges", "support_calls"]),
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["contract_type"]),
        ]
    )
    pipe = Pipeline(
        [
            ("pre", pre),
            (
                "clf",
                LogisticRegression(
                    C=params["C"],
                    max_iter=params["max_iter"],
                    random_state=params["seed"],
                ),
            ),
        ]
    )
    pipe.fit(X_train, y_train)

    Path("models").mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, "models/model.joblib")
    print(f"[train] Trained LogisticRegression(C={params['C']}) -> models/model.joblib")


if __name__ == "__main__":
    main()
