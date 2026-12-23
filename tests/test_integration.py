import pytest
from fastapi.testclient import TestClient

from api.main import app


class ModeleEnPanne:
    model_name = "modele en panne (test)"

    def __init__(self, erreur):
        self.erreur = erreur

    def predict(self, text):
        raise self.erreur


@pytest.fixture
def api_demarree():
    with TestClient(app) as c:
        yield c


@pytest.mark.parametrize(
    "erreur, code",
    [(RuntimeError("panne"), 500), (ValueError("texte refuse"), 422)],
)
def test_erreur_du_modele(api_demarree, monkeypatch, erreur, code):
    monkeypatch.setattr(app.state, "classifier", ModeleEnPanne(erreur))
    reponse = api_demarree.post("/predict", json={"text": "Tres bien"})
    assert reponse.status_code == code


def test_sans_modele_repond_503(api_demarree, monkeypatch):
    monkeypatch.setattr(app.state, "classifier", None)
    reponse = api_demarree.post("/predict", json={"text": "Tres bien"})
    assert reponse.status_code == 503