"""Étape prepare : nettoyer, dédoublonner puis découper le jeu en train et test."""
from pathlib import Path

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

RACINE = Path(__file__).resolve().parents[1]


def preparer(df: pd.DataFrame, seed: int, test_size: float):
    df = df.dropna(subset=["review", "label"]).copy()
    df["review"] = df["review"].str.split().str.join(" ")
    df = df[df["review"] != ""].drop_duplicates(subset=["review"])
    return train_test_split(df, test_size=test_size, random_state=seed, stratify=df["label"])


def main() -> None:
    params = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["prepare"]
    df = pd.read_csv(RACINE / "data" / "demo_reviews.csv")
    train, test = preparer(df, params["seed"], params["test_size"])
    sortie = RACINE / "data" / "prepared"
    sortie.mkdir(parents=True, exist_ok=True)
    train.to_csv(sortie / "train.csv", index=False)
    test.to_csv(sortie / "test.csv", index=False)
    print(f"train : {len(train)} avis, test : {len(test)} avis")


if __name__ == "__main__":
    main()
