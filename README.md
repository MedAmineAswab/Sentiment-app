# sentiment-app

Analyse de sentiment d'avis clients en français (modèle, API, interface, MLOps, conteneurs), complétée par un RAG local qui répond à des questions sur le cours avec des citations vérifiées.

Projet fil rouge du module *Développement et déploiement d'applications intelligentes* (EMSI), réalisé individuellement par Mohamed Amine Aswab.

## Sommaire

1. [Fonctionnalités](#fonctionnalités)
2. [Architecture](#architecture)
3. [Installation](#installation)
4. [Modèle de sentiment](#modèle-de-sentiment)
5. [API, interface et ligne de commande](#api-interface-et-ligne-de-commande)
6. [Docker Compose](#docker-compose)
7. [MLflow et DVC](#mlflow-et-dvc)
8. [RAG local](#rag-local)
9. [Tests et intégration continue](#tests-et-intégration-continue)
10. [Structure du dépôt](#structure-du-dépôt)
11. [Limites connues](#limites-connues)

## Fonctionnalités

| TP | Contenu |
|---|---|
| 1 | Cadrage de cas d'usage et environnement (`docs/cadrage/`) |
| 2 | Modèle TF-IDF et régression logistique (`src/train.py`) |
| 3 et 4 | API FastAPI, validation Pydantic, gestion des erreurs, tests |
| 5 | Interface Streamlit, suivi MLflow, pipeline DVC |
| 6 | Paquet Python, images Docker, Docker Compose |
| 7 | RAG local : Ollama, embeddings Granite, ChromaDB |

## Architecture

```text
Sentiment :  Streamlit ──HTTP──▶ FastAPI ──▶ sentiment_app ──▶ models/sentiment.joblib

RAG :        question ─▶ embedding ─▶ ChromaDB (top-k) ─▶ seuil ─▶ LLM (Ollama, JSON)
                                                                      │
             réponse citée ou abstention ◀─ vérification des citations ◀┘
```

Les deux chaînes sont indépendantes : le RAG est exposé par `api/rag_main.py`, pas encore par `api/main.py`.

## Installation

Prérequis : Python 3.11 ou plus, Git, et Docker pour les conteneurs.

```bash
git clone https://github.com/MedAmineAswab/Sentiment-app.git
cd Sentiment-app
python -m venv .venv
source .venv/bin/activate          # PowerShell : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env               # PowerShell : Copy-Item .env.example .env
python scripts/check_setup.py
```

| Fichier de dépendances | Usage |
|---|---|
| `requirements.txt` | Développement et tests |
| `requirements-api.txt` | Image de l'API |
| `requirements-ui.txt` | Image de l'interface |
| `requirements-rag.txt` | RAG (après PyTorch CPU) |

## Modèle de sentiment

```bash
python src/make_demo.py      # jeu de démonstration déterministe
python src/train.py          # produit models/sentiment.joblib et models/metrics.json
python src/evaluate.py       # matrice de confusion
python src/predict.py "Livraison rapide, très satisfait"
```

`train.py` et `evaluate.py` acceptent `--allocine` pour le jeu public Allociné. Le modèle n'est pas versionné : il faut l'entraîner avant de lancer l'API.

L'API renvoie `INDETERMINE` quand la confiance est inférieure à 0,60 : un humain doit alors trancher.

## API, interface et ligne de commande

```bash
uvicorn api.main:app --reload        # http://localhost:8000/docs
streamlit run ui/app.py              # http://localhost:8501 (API démarrée)
```

| Route | Rôle | Codes d'erreur |
|---|---|---|
| `GET /` | Accueil | |
| `GET /health` | État et nom du modèle | 503 |
| `POST /predict` | Classe un avis (1 à 2000 caractères) | 422, 500, 503 |

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Livraison rapide, produit conforme, très satisfait"}'
```

La réponse contient `label` (`POSITIVE`, `NEGATIVE` ou `INDETERMINE`), `score` et `text` (100 premiers caractères).

L'interface analyse un avis ou un fichier CSV avec une colonne `text`, et permet de télécharger les résultats.

Ligne de commande, après installation du paquet :

```bash
pip install -e ".[ui]"
sentiment --version
sentiment predict "Produit cassé et service injoignable"
sentiment serve
sentiment ui
```

| Variable | Rôle |
|---|---|
| `MODEL_PATH` ou `SENTIMENT_MODELE` | Chemin du modèle |
| `API_URL` | Adresse de l'API vue par l'interface |

## Docker Compose

Le modèle doit exister dans `models/` et le fichier `.env` à la racine.

```bash
docker compose up -d --build --wait
docker compose ps
docker compose --profile tracking up -d mlflow    # facultatif, port 5000
docker compose down
python scripts/smoke_test.py                      # test de réception complet
```

L'image de l'API est construite en deux étapes, s'exécute avec un utilisateur non root et possède un contrôle de santé. Le modèle est monté en lecture seule. `etapes/` conserve les Dockerfile v1 et v2 utilisés pour les mesures du TP6 (voir `RAPPORT_TP6.md`).

Variables de `.env` : `API_PORT`, `UI_PORT`, `MLFLOW_PORT`, `UVICORN_LOG_LEVEL`.

## MLflow et DVC

```bash
python src/make_demo.py
dvc repro                        # étapes prepare puis train
python src/promote.py            # alias champion si F1 macro >= 0,80
python src/predict_registre.py "Service impeccable"
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Définir `MLFLOW_TRACKING_URI=sqlite:///mlflow.db` avant ces commandes. Les paramètres sont dans `params.yaml`. Le stockage distant DVC est configuré dans le workflow TP5 pour la durée d'une exécution : hors CI, régénérez les données avec `make_demo.py`.

## RAG local

### Installation

Installer [Ollama](https://ollama.com), puis :

```bash
ollama pull qwen2.5:3b
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-rag.txt
python -c "from sentence_transformers import SentenceTransformer as S; S('ibm-granite/granite-embedding-107m-multilingual')"
```

Ajouter le contenu de `.env.rag.example` à `.env`, puis `HF_HUB_OFFLINE=1`.

### Utilisation

```bash
python verif_tp7.py                      # prérequis
python -m rag.ingest                     # indexe data/corpus (--vider pour reconstruire)
uvicorn api.rag_main:app --port 8000
```

| Route | Rôle |
|---|---|
| `POST /v1/rag/ask` | `question` (3 à 500 caractères), `k` (1 à 10), `tp` facultatif (ex. `TP7`) |
| `POST /v1/rag/ingest` | Réindexe le corpus |
| `GET /v1/rag/stats` | Nombre de chunks et modèle utilisé |

### Variables

| Variable | Valeur par défaut |
|---|---|
| `LLM_BASE_URL` | `http://localhost:11434/v1` |
| `LLM_MODEL` | `qwen2.5:3b` |
| `EMB_MODEL` | `ibm-granite/granite-embedding-107m-multilingual` |
| `CHROMA_DIR` | `data/chroma` |
| `RAG_SEUIL` | `0.60` |

### Abstention et sécurité

Trois barrières : un seuil de pertinence, une consigne d'abstention dans le prompt, puis la vérification par le code que chaque citation figure dans un passage fourni. Les commentaires HTML sont retirés du corpus à l'ingestion. Un texte visible malveillant n'est pas filtré : il faut contrôler qui peut modifier le corpus. `pieges/` contient un document d'essai.

### Évaluation

```bash
python -m rag.eval --recherche
python -m rag.eval
```

Mesures du 24/12/2026 (runner GitHub sur CPU, seuil 0,60, 15 questions) :

| Métrique | Valeur |
|---|---|
| Rappel@4 | 1,0 |
| Exactitude des citations | 0,3 |
| Fidélité par mots-clés | 0,8 |
| Abstention hors corpus | 1,0 |

## Tests et intégration continue

```bash
pytest -q
pytest -q --cov=api --cov-report=term-missing --cov-fail-under=95
ruff check --select E4,E7,E9,F .
MYPYPATH=src mypy --disable-error-code=import-untyped api
```

| Workflow | Contenu |
|---|---|
| `ci.yml` | Diagnostic, ruff, mypy, tests avec couverture, installation de la roue |
| `tp5.yml` | DVC, MLflow, promotion du modèle |
| `tp6.yml` | Mesures Docker, Compose, test de réception |
| `tp7.yml` | RAG complet avec Ollama (branche `feature/rag` ou lancement manuel) |

Les résultats des workflows TP5 à TP7 sont téléchargeables dans les artefacts de l'exécution. Sans les bibliothèques RAG, `tests/test_rag.py` est ignoré et `tests/test_rag_api.py` teste les routes avec un faux pipeline.

## Structure du dépôt

```text
api/             API de sentiment et routes RAG
sentiment_app/   paquet : prédiction et commande « sentiment »
src/             préparation, entraînement, évaluation, promotion
ui/              interface Streamlit
llm/             client du modèle de langage
rag/             découpage, index, recherche, génération, évaluation
data/            corpus du RAG, jeu d'évaluation, pointeur DVC
models/          modèle (non versionné) et métriques
tests/           tests pytest
scripts/         diagnostic, test de réception, essais du TP7
docs/            fiches de cadrage
etapes/          Dockerfile intermédiaires du TP6
pieges/          document d'injection pour le TP7
```

## Limites connues

- Le RAG n'est pas branché dans `api/main.py` et n'est pas inclus dans l'image Docker.
- L'exactitude des citations (0,3) est loin de la cible du TP (0,8) : le système s'abstient souvent à tort.
- La recherche renvoie toujours des passages ; aucun seuil ne sépare les questions du cours (minimum 0,59) des questions hors sujet (maximum 0,74).
- L'API de sentiment autorise toutes les origines CORS et n'a pas d'authentification : à restreindre avant toute mise en production.
- Le modèle est entraîné par défaut sur des données de démonstration.
