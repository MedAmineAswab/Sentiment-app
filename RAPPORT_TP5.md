# TP5 : MLflow et DVC

Nom : …

Exécution réalisée avec GitHub Actions (workflow « TP5 MLflow et DVC »), sur le projet sentiment-app (2 classes : positive et negative).

## 1. Les trois essais

Après nettoyage et dédoublonnage : 153 avis d'entraînement et 39 de test.

| n-grammes | F1 macro | Run MLflow |
|---|---|---|
| 1 | 0,7692 | `1865e45ab5e249a6a7d29c1224ff8268` |
| 2 (référence) | 0,7947 | `ea3fff3681284c058a9902a451fa4485` |
| 3 | 0,8718 | `aeeef2c591e74a7080df0831a0b2e333` |

## 2. Questions

**1. Pourquoi le F1 macro ?** Il calcule le F1 de chaque classe puis en fait la moyenne : chaque classe compte autant. Avec 90 avis positifs et 10 négatifs, un modèle qui répond toujours « positive » a une exactitude de 0,90, mais un F1 macro d'environ 0,47.

**2. Quel modèle est le meilleur ?** Le modèle avec les n-grammes de 1 à 3 (0,8718). Ici, un vocabulaire plus riche améliore le score, peut-être parce que les suites de mots aident à lire les avis qui se retournent. On ne peut pas en faire une règle : le jeu de test ne contient que 39 avis, et une seule réponse change sensiblement le score.

**3. Où sont les informations d'un run ?** Les paramètres et la métrique `f1_macro` sont dans la base `mlflow.db`. Le fichier `metrics_dvc.json` et le modèle sont des artefacts du run. Avec la configuration par défaut, le modèle du meilleur run est sous `mlruns/1/aeeef2c591e74a7080df0831a0b2e333/artifacts/model` (chemin déduit, l'interface MLflow n'a pas été ouverte dans GitHub Actions).

**4. Rôle de l'alias `champion`.** Il désigne la version à servir. Le code charge `models:/sentiment@champion` : pour changer de modèle ou revenir en arrière, on déplace l'alias sans modifier le code.

**5. Pourquoi un code non nul en cas de refus ?** La CI considère alors l'étape comme un échec et arrête les étapes suivantes : un modèle sous le seuil n'est pas déployé. Dans notre workflow, le refus est testé volontairement.

**6. Que contient le fichier `.dvc` ?** Le hash MD5 (`02c2fbc7fef4364deeac586f9ce2a814`), la taille (24 721 octets), le type de hash et le nom du fichier. Git suit cette petite référence, et les données restent dans le cache et le stockage DVC.

**7. Restaurer les données.** Après suppression du CSV et du cache DVC, `dvc pull` a récupéré le fichier depuis le stockage distant (1 fichier récupéré, 1 ajouté). En équipe, ce stockage permet à chacun d'obtenir la même version des données. Ici, c'est un dossier temporaire du runner : en projet réel, il faut un stockage partagé et durable.

**8. `deps`, `params`, `outs`, `metrics`.** `deps` : les fichiers dont dépend une étape. `params` : les valeurs lues dans `params.yaml`. `outs` : les fichiers produits. `metrics` : les mesures à comparer. Modifier `src/train.py` relance `train`, mais pas `prepare`.

**9. Passage de `min_df` de 2 à 3.** Seule l'étape `train` est relancée, car `min_df` n'est déclaré que pour elle. Le F1 reste à 0,7947 (la valeur 0,8312 de l'énoncé concerne un autre jeu de données).

**10. `main` et `workspace`.** `main` est l'état enregistré dans Git (n = 2, F1 0,7947). `workspace` est l'état courant des fichiers. Après `dvc exp run`, les résultats de l'expérience sont appliqués à l'espace de travail, d'où n = 3 et F1 0,8718.

**Bonus : `dvc.yaml` et `MLproject`.** `dvc.yaml` décrit les étapes, leurs dépendances et leurs sorties, et ne relance que ce qui a changé. `MLproject` décrit comment lancer une commande avec ses paramètres. Il ne gère pas l'enchaînement de `prepare` et `train` ni les versions des données.

## 3. Choix du seuil `min_f1`

Le seuil est fixé à 0,80 : le modèle de référence (0,7947) n'est pas promu à ce niveau, alors que le modèle n = 3 (0,8718) l'est, et un seuil de 0,90 le refuse. Limite : le meilleur essai est choisi sur le jeu de test, le score est donc un peu optimiste ; un jeu de validation séparé serait préférable.

## 4. Remarque sur le dédoublonnage

Le TP2 donnait un F1 macro de 0,879 sur les 290 avis. En retirant les doublons (192 avis restants), la référence descend à 0,795 : des avis identiques pouvaient se trouver à la fois dans l'entraînement et dans le test.

## 5. Tests

Exercice : `ngram_max` inférieur à 1 lève désormais une `ValueError`, vérifiée par un test.

Commande : `python -m pytest -q tests/test_mlops.py tests/test_model.py`

```text
7 passed, 16 warnings in 1.86s
```
