# TP6 : étapes à suivre (sans Docker sur votre PC)

Docker tourne dans GitHub Actions. Sur votre PC, il suffit de copier des fichiers et d'utiliser Git.

## 1. Copier les fichiers

Copiez le contenu de ce dossier à la racine de `Sentiment-app`, y compris les fichiers et dossiers qui commencent par un point. Acceptez de remplacer `api\model.py`, `sentiment_app\predict.py` et `.env.example`.

Ne copiez pas `ETAPES_TP6.md` si vous ne voulez pas le garder dans le dépôt. N'envoyez jamais de fichier `.env`.

| Fichier | Contrôle | Rôle |
|---|---|---|
| `api\model.py`, `sentiment_app\predict.py` | T2 | chemin du modèle lu dans `MODEL_PATH` |
| `etapes\Dockerfile.v1`, `etapes\Dockerfile.v2` | T3 à T5 | versions intermédiaires |
| `.dockerignore` | T3 | ce qui n'entre pas dans l'image |
| `Dockerfile` | T7 | version finale en deux étapes |
| `ui\Dockerfile` | T9 | image de l'interface |
| `docker-compose.yml` | T8 à T11 | services `api`, `ui`, `mlflow` |
| `requirements-api.txt`, `requirements-ui.txt` | T5, T9 | dépendances d'exécution |
| `scripts\smoke_test.py`, `tests\test_tp6_conformite.py` | T12 | vérifications du kit |
| `.github\workflows\tp6.yml` | T3 à T12 | exécute les manipulations Docker |
| `docs\RAPPORT_TP6.md` | T14 | rapport à compléter |

## 2. Envoyer

```powershell
cd $HOME\Desktop\Sentiment-app
git pull
git status
git add .dockerignore .env.example .github api sentiment_app ui scripts tests etapes docs Dockerfile docker-compose.yml requirements-api.txt requirements-ui.txt
git commit -m "TP6 : conteneurisation avec Docker Compose"
git push
```

## 3. Vérifier

Dans **Actions**, trois workflows doivent être verts : **CI**, **TP5 MLflow et DVC** et **TP6 Docker**. Si une étape est rouge, copiez son journal.

## 4. Récupérer les mesures

**Actions → TP6 Docker → dernière exécution → Artifacts → resultats-tp6**.

| Fichier | À reporter dans le rapport |
|---|---|
| `T3_*.txt` | taille du contexte, présence de `.env` dans l'image v1 |
| `temps.txt` (en millisecondes), `tailles.txt` | tableau des mesures |
| `T6_pannes.txt`, `T9_panne.txt` | difficultés : message, cause, correction |
| `T12_reception.txt`, `T12_pytest.txt` | test de réception (9/9 attendu) |

## 5. Terminer

1. Complétez `docs\RAPPORT_TP6.md` avec VOS mesures et les réponses Q1 à Q5.
2. Envoyez-le, puis posez l'étiquette :

```powershell
git add docs
git commit -m "TP6 : rapport"
git tag tp6
git push
git push origin tp6
```

## Différences avec la marche à suivre

- Le modèle s'appelle `sentiment.joblib` (et non `model.joblib`).
- Le code de prédiction est dans `sentiment_app`, qui est donc copié dans l'image.
- La v1 installe `requirements-api.txt` : installer tout `requirements.txt` serait très lourd. Signalez-le dans le rapport.
- Les commandes PowerShell Docker sont remplacées par le workflow, qui utilise leurs équivalents sous Linux.
- L'extension facultative (image autonome) n'est pas incluse.
