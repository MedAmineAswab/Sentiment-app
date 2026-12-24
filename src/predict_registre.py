"""Prédit avec le modèle models:/sentiment@champion du registre MLflow."""
import sys

import mlflow.sklearn

modele = mlflow.sklearn.load_model("models:/sentiment@champion")
for texte, etiquette in zip(sys.argv[1:], modele.predict(sys.argv[1:])):
    print(f"{etiquette}\t{texte}")
