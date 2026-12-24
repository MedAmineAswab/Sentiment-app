"""Étape train : entraîne le pipeline du TP2 et enregistre le run dans MLflow."""
import argparse
import json
import os
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from sklearn.metrics import f1_score

from train import construire_pipeline

RACINE = Path(__file__).resolve().parents[1]
EXPERIENCE = "sentiment-app"


def creer_modele(ngram_max: int, min_df: int, seed: int):
    if ngram_max < 1:
        raise ValueError("ngram_max doit être supérieur ou égal à 1")
    return construire_pipeline().set_params(
        tfidf__ngram_range=(1, ngram_max), tfidf__min_df=min_df, clf__random_state=seed
    )


def main(ngram_max: int | None = None) -> None:
    params = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["train"]
    if ngram_max is not None:
        params["ngram_max"] = ngram_max
    train = pd.read_csv(RACINE / "data" / "prepared" / "train.csv")
    test = pd.read_csv(RACINE / "data" / "prepared" / "test.csv")

    modele = creer_modele(params["ngram_max"], params["min_df"], params["seed"])
    modele.fit(train["review"], train["label"])
    f1 = float(f1_score(test["label"], modele.predict(test["review"]), average="macro"))

    (RACINE / "models").mkdir(exist_ok=True)
    joblib.dump(modele, RACINE / "models" / "sentiment.joblib")
    metriques = RACINE / "metrics_dvc.json"
    metriques.write_text(json.dumps({"f1_macro": round(f1, 4)}) + "\n", encoding="utf-8")

    # "mlflow run" crée déjà le run : dans ce cas on le reprend.
    if not os.environ.get("MLFLOW_RUN_ID"):
        mlflow.set_experiment(EXPERIENCE)
    with mlflow.start_run() as run:
        mlflow.log_params(params)
        mlflow.log_metric("f1_macro", f1)
        mlflow.log_artifact(str(metriques))
        mlflow.sklearn.log_model(modele, artifact_path="model")
    print(f"F1 macro (test) : {f1:.4f} | run MLflow : {run.info.run_id}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ngram-max", type=int)
    main(parser.parse_args().ngram_max)
