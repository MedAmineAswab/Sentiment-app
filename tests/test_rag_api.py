"""Routes RAG testées avec un faux pipeline : ni ChromaDB, ni modèle, ni Ollama."""
import importlib
import sys
from types import ModuleType, SimpleNamespace

import pytest
from fastapi.testclient import TestClient


class FauxPipeline:
    def __init__(self):
        col = SimpleNamespace(name="cours", count=lambda: 3)
        self.retriever = SimpleNamespace(col=col, emb=None)
        self.llm = SimpleNamespace(config=SimpleNamespace(model="faux", is_local=True))

    def ask(self, question, k=4, tp=None):
        return {
            "answer": {"reponse": "Hors corpus.", "citations": [], "confiance": 0.0, "hors_corpus": True},
            "hits": [{"source": "a.md", "section": "s", "score": 0.5}],
            "llm_appele": False,
        }


def _module(nom, **attributs):
    module = ModuleType(nom)
    module.__dict__.update(attributs)
    return module


@pytest.fixture
def app(monkeypatch):
    try:
        importlib.import_module("dotenv")
    except ImportError:
        monkeypatch.setitem(sys.modules, "dotenv", _module("dotenv", load_dotenv=lambda: None))
    monkeypatch.setitem(sys.modules, "rag.generate", _module("rag.generate", RagPipeline=FauxPipeline))
    monkeypatch.setitem(sys.modules, "rag.ingest", _module("rag.ingest", ingerer=lambda col, emb: {}))
    sys.modules.pop("api.rag_main", None)
    yield importlib.import_module("api.rag_main").app
    sys.modules.pop("api.rag_main", None)


def test_routes_rag(app):
    with TestClient(app) as client:
        assert client.get("/health").json()["rag"] is True
        reponse = client.post("/v1/rag/ask", json={"question": "Une question"})
        assert reponse.status_code == 200
        assert reponse.json()["answer"]["hors_corpus"] is True
        assert client.post("/v1/rag/ask", json={"question": "ok"}).status_code == 422
        assert client.get("/v1/rag/stats").json()["chunks"] == 3
        assert client.post("/v1/rag/ingest").json() == {"fichiers": {}, "total": 3}


def test_rag_non_initialise(app):
    app.state.rag = None
    reponse = TestClient(app).post("/v1/rag/ask", json={"question": "Une question"})
    assert reponse.status_code == 503
