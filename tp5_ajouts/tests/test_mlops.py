import mlflow
import pandas as pd
import pytest

from prepare import preparer
from promote import promouvoir
from train_mlflow import creer_modele


def test_preparer_sans_doublon_ni_fuite():
    df = pd.DataFrame(
        {"review": [f"avis {i}" for i in range(20)] * 2, "label": ["positive", "negative"] * 20}
    )
    train, test = preparer(df, 42, 0.2)
    assert len(train) + len(test) == 20
    assert not set(train["review"]) & set(test["review"])


def test_ngram_max_inferieur_a_un_refuse():
    with pytest.raises(ValueError):
        creer_modele(0, 2, 42)


def test_promotion_refusee_sous_le_seuil(tmp_path, monkeypatch):
    uri = f"sqlite:///{tmp_path / 'mlflow.db'}"
    monkeypatch.setenv("MLFLOW_TRACKING_URI", uri)
    mlflow.set_tracking_uri(uri)
    mlflow.create_experiment("essai", artifact_location=(tmp_path / "a").as_uri())
    mlflow.set_experiment("essai")
    with mlflow.start_run():
        mlflow.log_metric("f1_macro", 0.5)
    try:
        assert promouvoir(0.8, "essai") is False
    finally:
        mlflow.set_tracking_uri(None)
