"""Promeut le meilleur run (F1 macro) avec l'alias champion, si le seuil est atteint."""
import argparse
from pathlib import Path

import mlflow
import yaml
from mlflow import MlflowClient

RACINE = Path(__file__).resolve().parents[1]


def promouvoir(seuil: float | None = None, experience: str = "sentiment-app") -> bool:
    params = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["promote"]
    seuil = params["min_f1"] if seuil is None else seuil
    client = MlflowClient()
    exp = client.get_experiment_by_name(experience)
    if exp is None:
        raise SystemExit("Aucun entraînement enregistré")
    meilleur = client.search_runs(
        [exp.experiment_id],
        filter_string="attributes.status = 'FINISHED'",
        order_by=["metrics.f1_macro DESC"],
        max_results=1,
    )[0]
    f1 = meilleur.data.metrics["f1_macro"]
    if f1 < seuil:
        print(f"Refusé : F1 {f1:.4f} < seuil {seuil} (run {meilleur.info.run_id})")
        return False
    version = mlflow.register_model(f"runs:/{meilleur.info.run_id}/model", params["model_name"])
    client.set_registered_model_alias(params["model_name"], params["alias"], version.version)
    print(f"Promu : version {version.version} (F1 {f1:.4f}, run {meilleur.info.run_id})")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seuil", type=float)
    raise SystemExit(0 if promouvoir(parser.parse_args().seuil) else 1)
