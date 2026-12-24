# Rapport de TP6 : conteneuriser l'API et la déployer avec Docker Compose

Binôme : travail individuel, Mohamed Amine Aswab   Date : 24/12/2026

## 1. Mesures

| Mesure | Valeur | Contrôle |
|---|---|---|
| Contexte envoyé à Docker, build v1 sans .dockerignore | 391,73 Mo | T3 |
| Contexte envoyé à Docker, build v1 avec .dockerignore | 89,73 ko | T3 |
| Fichier .env visible dans l'image v1 construite sans .dockerignore (oui/non) | oui | T3 |
| Taille de l'image v1 | 760 Mo sur disque (219 Mo compressés) | T4 |
| Temps de build v1 à froid (s) | 28,9 | T4 |
| Temps de build v1 après modification de api/main.py (s) | 28,8 | T4 |
| Taille de l'image v2 | 590 Mo sur disque (138 Mo compressés) | T5 |
| Temps de build v2 à froid (s) | 25,7 | T5 |
| Temps de build v2 après modification de api/main.py (s) | 0,9 | T5 |
| Temps de build v2 après modification de requirements-api.txt (s) | 24,9 | T5 |
| Taille de l'image v3 (multi-étapes) | 607 Mo sur disque (142 Mo compressés) | T7 |

### Analyse des mesures

- **Contexte de build :** le `.dockerignore` le fait passer de 391,73 Mo à 89,73 ko. Sans lui, `.env`, `.venv` et `.git` se retrouvent dans l'image.
- **Cache :** en v1, `COPY . .` précède `pip install`, donc toute modification du code relance l'installation (28,8 s). En v2, une modification de `api/main.py` ne prend que 0,9 s, alors qu'une modification de `requirements-api.txt` relance l'installation (24,9 s).
- **Multi-étapes :** dans ces mesures, v3 ne réduit pas la taille. Elle dépasse v2 de 17 Mo sur disque (4 Mo compressés).
- **Vérifications complémentaires :** l'API s'exécute avec l'utilisateur `appuser` (uid 10001), son état est `healthy`, et les tests donnent 26 réussites avec 5 avertissements de dépréciation.

## 2. Test de réception

```
== Test de réception TP6 ==
1) Démarrage : docker compose up -d --wait --wait-timeout 180 --build
  [OK    ] docker compose up --wait (services healthy)
2) API
  [OK    ] GET /health répond 200 (code 200)
  [OK    ] l'API annonce son modèle ({"status":"OK","model":"tfidf-logreg (TP2, models/sentiment.joblib)"})
  [OK    ] POST /predict avis positif (pas NEGATIVE) ({"label":"POSITIVE","score":0.777,"text":"Livraison rapide, produit conforme, tr)
  [OK    ] POST /predict avis négatif (pas POSITIVE) ({"label":"NEGATIVE","score":0.7465,"text":"Produit cassé et service injoignable,)
  [OK    ] POST /predict texte vide refusé (422) (code 422)
3) Interface
  [OK    ] Streamlit répond (/_stcore/health) (code 200)
4) Hygiène de l'image
  [OK    ] l'API ne tourne pas en root (uid 10001)
  [OK    ] aucun .env dans l'image

5) Arrêt : docker compose down

Résultat : 9/9 vérifications réussies
```

## 3. Réponses aux questions

1.
2.
3.
4.
5.

## 4. Difficultés rencontrées

| Symptôme (message exact) | Cause | Correction |
|---|---|---|
| `FileNotFoundError: modèle introuvable : /models/sentiment.joblib` puis `Application startup failed. Exiting.` | Conteneur lancé sans le volume contenant le modèle | Monter le dossier du modèle sur `/models` |
| `curl: (56) Recv failure: Connection reset by peer` | Uvicorn écoute sur 127.0.0.1, inaccessible via le port publié | Lancer Uvicorn avec `--host 0.0.0.0` |
| `dependency failed to start: container sentiment-app-api-1 is unhealthy` | L'API redémarre en boucle (code 3) : échec au démarrage, `ui` reste à l'état `Created` | Corriger la cause du démarrage (voir `docker compose logs api`) ; les deux services sont ensuite `healthy` |

## 5. Extension (facultative)

Non réalisée.

## 6. Répartition du travail

| Membre | Contributions |
|---|---|
| Mohamed Amine Aswab | Ensemble du TP (travail individuel) |
