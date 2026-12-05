"""Stage 1: Read raw CSV, validate, and split into train.csv and test.csv."""

from pathlib import Path
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split


def main() -> None:
    params = yaml.safe_load(Path("params.yaml").read_text(encoding="utf-8"))["prepare"]
    df = pd.read_csv("data/raw/customers_sample.csv")

    assert not df.isnull().any().any(), "Missing values found!"
    df = df.drop(columns=["customer_id"])

    train_df, test_df = train_test_split(
        df,
        test_size=params["test_size"],
        random_state=params["seed"],
        stratify=df["churn"],
    )

    out_dir = Path("data/processed")
    out_dir.mkdir(parents=True, exist_ok=True)
    train_df.to_csv(out_dir / "train.csv", index=False)
    test_df.to_csv(out_dir / "test.csv", index=False)
    print(f"[prepare] total={len(df)} -> train={len(train_df)}, test={len(test_df)}")


if __name__ == "__main__":
    main()
