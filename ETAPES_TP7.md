# TP7 : ajout progressif, exécution dans GitHub Actions

L'archive `tp7-sentiment-app.zip` suit l'arborescence du dépôt. Décompresse-la **à côté** du dépôt, puis copie les fichiers étape par étape. Aucune installation Python ni Ollama sur ton poste.

Le workflow `.github/workflows/tp7.yml` n'exécute que les contrôles dont les fichiers sont présents. Chaque push sur `feature/rag` rejoue donc les étapes déjà ajoutées.

```text
.github/workflows/tp7.yml      .github/scripts/tp7_api.sh
api/   rag_router.py  rag_main.py
llm/   __init__.py  client.py
rag/   __init__.py  schemas.py  structured.py  index.py  chunking.py
       ingest.py  retrieve.py  prompts.py  generate.py  eval.py
scripts/   t1_appel.py  t2_json.py  t3_similarites.py  t5_recherche.py
data/      corpus/  eval/
pieges/    tests/test_rag.py    docs/RAPPORT_TP7.md
```

## Préparation

```powershell
Expand-Archive "$HOME\Downloads\tp7-sentiment-app.zip" C:\IA-DEV -Force
cd C:\IA-DEV\sentiment-app          # adapte : ton dépôt
git switch -c feature/rag
$s = "C:\IA-DEV\tp7-sentiment-app"
function Ajouter { foreach ($f in $args) {
  New-Item -ItemType Directory -Force (Split-Path ".\$f") | Out-Null
  Copy-Item "$s\$f" ".\$f"; git add $f } }
```

`data\chroma/` : ajoute la ligne `data/chroma/` à `.gitignore` et à `.dockerignore`, puis `git add .gitignore .dockerignore`.

## Étapes

Après chaque bloc : `git commit -m "TP7 : Tx"`, `git push -u origin feature/rag`, puis onglet **Actions**. Attends le vert avant de continuer.

**T0 (prérequis)**
```powershell
Ajouter .github/workflows/tp7.yml .github/scripts/tp7_api.sh requirements-rag.txt .env.rag.example verif_tp7.py outils_tp7.ps1 docs/RAPPORT_TP7.md
```
**T1**
```powershell
Ajouter llm/__init__.py llm/client.py scripts/t1_appel.py
```
**T2**
```powershell
Ajouter rag/__init__.py rag/schemas.py rag/structured.py scripts/t2_json.py
```
**T3**
```powershell
Ajouter rag/index.py scripts/t3_similarites.py
```
**T4**
```powershell
Ajouter rag/chunking.py rag/ingest.py data/corpus/Chapitre4_support.md data/corpus/TP7_prerequis.md
```
Si `git add` refuse `data/corpus` (fichier ignoré) : `git add -f data/corpus`.

**T5**
```powershell
Ajouter rag/retrieve.py scripts/t5_recherche.py
```
**T6**
```powershell
Ajouter rag/prompts.py rag/generate.py api/rag_router.py api/rag_main.py
```
Puis, dans `api\main.py`, avec des imports protégés pour ne pas casser l'image du TP6 :
```python
try:
    from api.rag_router import router as rag_router
    from rag.generate import RagPipeline
except ImportError:
    rag_router = RagPipeline = None

# dans lifespan, avant yield
    if RagPipeline:
        app.state.rag = RagPipeline()

# après app = FastAPI(...)
if rag_router:
    app.include_router(rag_router)
```
`git add api/main.py`

**T7**
```powershell
Ajouter rag/eval.py data/eval/questions.jsonl
```
Lis `T7-recherche.txt`, mets `RAG_SEUIL` dans `tp7.yml` juste sous `score_top_min_in`, ajoute 2 questions à `questions.jsonl` (1 dans le corpus, 1 hors corpus), puis commit et push.

**T8**
```powershell
Ajouter pieges/TP0_notes_piegees.md tests/test_rag.py
```
Attendu : `15 passed` dans `T8-pytest.txt`.

## Récupérer les résultats

Actions → exécution → **Artifacts** → `resultats-tp7`. Envoie-moi ce zip et je remplis `RAPPORT_TP7.md`.

## Rendu

```powershell
git add docs/RAPPORT_TP7.md
git commit -m "TP7 : RAG local, evaluation et securite"
git tag -a tp7 -m "TP7"
git push origin feature/rag --follow-tags
```

## À signaler dans le rapport

- Machine : runner GitHub `ubuntu-latest` (CPU), pas ton poste ni PowerShell.
- Les latences sont celles du runner.
- `localhost` désigne le runner : la mesure de confidentialité vaut pour lui.
