"""Raccord entre l'API et le modèle entraîné au TP2.

L'API n'entraîne rien et ne connaît pas scikit-learn : elle appelle la fonction
predict() de src/predict.py, qui charge models/sentiment.joblib une seule fois.
"""
from sentiment_app.predict import charger_modele, chemin_modele
from sentiment_app.predict import predict as _predict

MODEL_PATH = chemin_modele()  # MODEL_PATH (conteneur), SENTIMENT_MODELE, sinon models/
SEUIL_ABSTENTION = 0.60

class SentimentClassifier:
    """Enveloppe du modèle TP2 avec l'interface attendue par l'API."""

    model_name = "tfidf-logreg (TP2, models/sentiment.joblib)"

    def __init__(self) -> None:
        charger_modele()  # échoue immédiatement si le joblib manque : on ne démarre pas sans modèle

    def predict(self, text: str) -> dict:
        """Renvoie le verdict, ou INDETERMINE sous le seuil de confiance."""
        r = _predict(text)  # lève ValueError si le texte est vide
        label = r["label"].upper() if r["score"] >= SEUIL_ABSTENTION else "INDETERMINE"
        return {"label": label, "score": r["score"], "text": text[:100]}


def load_model() -> SentimentClassifier:
    """Construit le classifier (le cache de chargement est dans src/predict.py)."""
    return SentimentClassifier()
