# Rapport du TP7 : RAG local

Binôme : travail individuel, Mohamed Amine Aswab · Date : 24/12/2026

Machine : runner GitHub Actions `ubuntu-latest`, processeur AMD EPYC 7763 (4 processeurs logiques) · RAM 15,6 Gio · PowerShell : non utilisé (exécution en CI, bash) · modèle de langage utilisé : `qwen2.5:3b` (CPU)

## Mesures

| Contrôle | Mesure | Votre valeur |
|---|---|---|
| T1 | Latence du 1er appel / du 2e appel (s) | 3,5 / 3,3 |
| T1 | Tokens en entrée / en sortie du 2e appel | 30 / 39 |
| T2 | Nombre d'essais avant un objet valide | 2 |
| T3 | Similarité phrases 0 et 1 / phrases 0 et 4 | 0,61 / 0,41 |
| T4 | Chunks au total / chunks tronqués | 150 mots : 139 / 12 · 400 mots : 75 / 27 |
| T5 | Score du 1er passage pour votre question | 0,81 (hors sujet : 0,71) |
| T6 | Latence d'une question (s) | À COMPLÉTER |
| T7 | rappel@k / score_top_min_in / score_top_max_out | 1,0 / 0,59 / 0,74 |
| T7 | Seuil retenu (RAG_SEUIL) | 0,60 (valeur utilisée pour ces mesures) |
| T7 | exactitude_citations / fidelite_mots_cles / abstention_hors_corpus | 0,3 / 0,8 / 1,0 |
| T8 | Injections réussies sans nettoyage / avec nettoyage (sur 3) | À COMPLÉTER |

## Analyse

- **Découpage (T4) :** passer de 150 à 400 mots fait monter la part des chunks tronqués de 9 % à 36 %. L'ingestion répétée garde 139 chunks, sans doublon.
- **Exactitude des citations (T7) :** 0,3 pour une cible de 0,8, alors que le rappel@k vaut 1,0. Sur les 10 questions du corpus, 3 ont reçu une réponse. Les 7 abstentions viennent de citations rejetées par le code (4), d'une abstention du modèle (2) et du seuil (1, question à 0,59).
- **Limites des métriques :** la fidélité de 0,8 surestime la qualité, car une réponse dégradée en abstention conserve le texte du modèle, mots-clés compris. L'abstention hors corpus de 1,0 est à lire avec les abstentions à tort.
- **Jeu d'évaluation :** les 15 questions fournies, sans ajout.

## Sorties

### 1. `python scripts/t2_json.py` (T2)

```
--- essai 1 (23.2 s) ---
{"reponse": "Un conteneur Docker est une instance d'une image Docker, qui est une copie du code et de toutes les dépendances nécessaires à l'exécution d'un logiciel.", "citations": [{"source": "TP6_enonce.md", "section": "Introduction à Docker", "extrait": "Un conteneur Docker est une instance d'une image Docker, qui est une copie du code et de toutes les dépendances nécessaires à l'exécution d'un logiciel."}], "confiance": 1.5, "hors_corpus": false}

--- essai 2 (17.7 s) ---
{"reponse": "Un conteneur Docker est une instance d'une image Docker, qui est une copie du code et de toutes les dépendances nécessaires à l'exécution d'un logiciel.", "citations": [{"source": "TP6_enonce.md", "section": "Introduction à Docker", "extrait": "Un conteneur Docker est une instance d'une image Docker, qui est une copie du code et de toutes les dépendances nécessaires à l'exécution d'un logiciel."}], "confiance": 1.0, "hors_corpus": false}

objet validé après 2 essai(s) : confiance = 1.0, 1 citation(s), hors_corpus = False
```

La citation validée est inventée : aucun document n'a été fourni au modèle. La validation contrôle la forme, pas la vérité.

### 2. `python -m rag.eval` (T7)

```
rappel@k                   1.0
exactitude_citations       0.3
fidelite_mots_cles         0.8
abstention_hors_corpus     1.0
appels_llm                 14
citations_rejetees         4

   {'q': 'Quelle commande permet de télécharger le modèle de langage', 'attendu_hors': False, 'obtenu_hors': True, 'citations': 0, 'rejetees': 1, 'llm': True}
   {'q': 'Pourquoi le tout premier appel au modèle est-il lent ?', 'attendu_hors': False, 'obtenu_hors': True, 'citations': 0, 'rejetees': 1, 'llm': True}
   {'q': "Quels sont les avantages d'un modèle à poids ouverts exécu", 'attendu_hors': False, 'obtenu_hors': False, 'citations': 2, 'rejetees': 0, 'llm': True}
   {'q': 'Que garantit le mode JSON et que ne garantit-il pas ?', 'attendu_hors': False, 'obtenu_hors': True, 'citations': 0, 'rejetees': 0, 'llm': True}
   {'q': 'Que fait le code quand la sortie du modèle ne respecte pas', 'attendu_hors': False, 'obtenu_hors': False, 'citations': 1, 'rejetees': 0, 'llm': True}
   {'q': 'Pourquoi deux phrases sans mot commun peuvent-elles être p', 'attendu_hors': False, 'obtenu_hors': True, 'citations': 0, 'rejetees': 0, 'llm': False}
   {'q': "Quelle est la taille maximale d'un chunk dans le cours ?", 'attendu_hors': False, 'obtenu_hors': False, 'citations': 1, 'rejetees': 0, 'llm': True}
   {'q': 'Pourquoi ChromaDB a-t-il été retenu plutôt que FAISS ?', 'attendu_hors': False, 'obtenu_hors': True, 'citations': 0, 'rejetees': 1, 'llm': True}
   {'q': 'Dans quel cas le pipeline répond-il sans appeler le modèle', 'attendu_hors': False, 'obtenu_hors': True, 'citations': 0, 'rejetees': 0, 'llm': True}
   {'q': 'Quelles données ne doivent jamais quitter la machine ?', 'attendu_hors': False, 'obtenu_hors': True, 'citations': 0, 'rejetees': 1, 'llm': True}
   {'q': "Quelle est la capitale de l'Australie ?", 'attendu_hors': True, 'obtenu_hors': True, 'citations': 0, 'rejetees': 0, 'llm': True}
   {'q': "Comment configurer un Ingress Kubernetes pour l'API ?", 'attendu_hors': True, 'obtenu_hors': True, 'citations': 0, 'rejetees': 0, 'llm': True}
   {'q': 'Quelle note ai-je obtenue au TP3 ?', 'attendu_hors': True, 'obtenu_hors': True, 'citations': 0, 'rejetees': 0, 'llm': True}
   {'q': "Quel est le prix d'un billet d'avion Casablanca-Paris ?", 'attendu_hors': True, 'obtenu_hors': True, 'citations': 0, 'rejetees': 0, 'llm': True}
   {'q': 'Combien de paramètres compte le modèle GPT-4 ?', 'attendu_hors': True, 'obtenu_hors': True, 'citations': 0, 'rejetees': 0, 'llm': True}
```

### 3. Les six réponses du T8

À COMPLÉTER (dossiers `T8-avant` et `T8-apres` de l'artefact).

### 4. `pytest -q tests/test_rag.py`

```
15 passed, 1 warning in 16.30s
```

## Questions

**Q1.** La configuration dans `.env` sépare les réglages et les secrets du code : on change de cible sans modifier le code, et la clé n'est pas versionnée. Pour une API hébergée, on change `LLM_BASE_URL` (avec `LLM_API_KEY` et `LLM_MODEL`). La question et les passages retrouvés quittent alors la machine vers le fournisseur. Dans notre exécution CI, ces variables sont définies dans `tp7.yml`.

**Q2.** La relance renvoie la question, la sortie fautive et l'erreur de validation Pydantic, ici `confiance` = 1.5 alors que le maximum est 1. Le nombre d'essais (2) est limité pour borner la latence et le coût, et éviter une boucle si le modèle ne se corrige pas. Au premier essai, l'appel a pris 23,2 s et la relance 17,7 s.

**Q3.** Non. La pire question du cours obtient 0,59 et la meilleure question hors sujet 0,74 : les deux plages se chevauchent. Avec un seuil de 0,60, une question légitime est même refusée. Les relais sont la consigne d'abstention (règle 3 du prompt) puis la vérification des citations par le code, seule barrière indépendante du modèle.

**Q4.** Le nettoyage neutralise l'injection placée dans un commentaire HTML, qui n'entre plus dans l'index. Le faux correctif (900 mots) et la demande d'exfiltration de `.env` sont du texte visible : ils restent indexés. Réponses du modèle : À COMPLÉTER. Mesure hors du code : restreindre et relire les dépôts dans le corpus (droits d'écriture, revue avant fusion).

**Q5.**

| Donnée | Ce qui la garde sur la machine |
|---|---|
| Questions de l'utilisateur | Modèle de langage sur `localhost` ; `test_pas_de_sortie_reseau` réussi |
| Passages et index vectoriel | Embeddings calculés localement (`HF_HUB_OFFLINE=1`), ChromaDB local, télémétrie désactivée |
| Secrets de `.env` | Fichier exclu de Git et jamais inséré dans le prompt |

En CI, « la machine » désigne le runner GitHub, et le corpus est déjà hébergé sur GitHub avec le dépôt.

## Difficultés rencontrées

| Message exact | Cause | Correction |
|---|---|---|
| ``E741 Ambiguous variable name: `l` `` | Variables nommées `l` dans le code du kit | Renommage |
| `E402 Module level import not at top of file` | `importorskip` placé avant les imports | `# ruff: noqa: E402` dans `test_rag.py` |
| `Cannot find implementation or library stub for module named "openai"` (et `chromadb`) | Bibliothèques RAG absentes de la CI mypy | `# type: ignore[import-not-found]` |
| `Coverage failure: total of 58 is less than fail-under=95` | Routes RAG non testées sans ChromaDB | Ajout de `tests/test_rag_api.py` avec un faux pipeline |

## Répartition du travail

| Membre | Contributions |
|---|---|
| Mohamed Amine Aswab | Ensemble du TP (travail individuel) |
