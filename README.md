# Chatbot d'assistance Eneo — RAG avec citations vs approche intents/règles (« Rasa-like »)

Projet 5 — Master 2 DSC. Corpus : base conversationnelle JSON d'Eneo (fournisseur d'électricité, Cameroun).
Seed fixé à 42 (`config.py`). Tout tourne en local avec Ollama (aucune donnée envoyée à un service externe).

## Architecture
```
question ─> routeur (bge-m3 + régression logistique) ─┬─ humain          -> escalade conseiller
                                                      ├─ hors_perimetre  -> refus poli
                                                      └─ documentaire    -> RAG : Chroma (top-3 fiches) + qwen2.5:7b, avec citations
```
Baseline de comparaison (`baseline.py`) : NLU par intents (lemmatisation spaCy + TF-IDF + régression logistique)
et politique de dialogue à règles (`context_filter`), sans génération. Architecture de type Rasa/Dialogflow reproduite à la main
(Rasa n'est pas compatible avec Python 3.12).

## Installation
```
python -m pip install --no-cache-dir -r requirements.txt
python -m spacy download fr_core_news_sm
ollama pull bge-m3
ollama pull qwen2.5:7b
```

## Reproduire
1. `python build_fiches.py eneo_kb_sans_doublons.json fiches.json` — aplatit les arbres de dialogue en 243 fiches
2. `python index.py` — index Chroma (embeddings bge-m3)
3. `python router.py` — entraîne et évalue le routeur
4. `python evaluate.py` — 50 questions annotées : RAG vs baseline, escalade, robustesse, juge LLM (résultats dans `results/`)
5. `python ragas_eval.py 8` — RAGAS sur un sous-ensemble (optionnel, lent)
6. `python app.py` — interface Gradio (http://127.0.0.1:7860)

## Fichiers
| Fichier | Rôle |
|---|---|
| `eneo_kb_sans_doublons.json` | corpus d'origine dédoublonné (719 -> 687 intents) |
| `fiches.json` | 243 fiches (1 fiche = 1 arbre de dialogue aplati) |
| `test_set_50.csv` | 50 questions annotées : 30 documentaires, 10 pièges, 10 hors périmètre |
| `rag.py`, `pipeline.py`, `router.py`, `baseline.py` | systèmes |
| `evaluate.py`, `ragas_eval.py` | évaluation |
| `app.py` | interface Gradio avec bouton « parler à un humain » et journal anonymisé |

## Limites connues
Voir le rapport : latence élevée sur CPU, fidélité imparfaite sur les questions pièges, corpus avec placeholders non renseignés,
jeu de test de petite taille, juge LLM local bruité.
