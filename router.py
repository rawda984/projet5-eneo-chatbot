"""Routeur d'intentions : documentaire / hors_perimetre / humain.
Embeddings bge-m3 (multilingue) + régression logistique. Alternative si le temps le permet :
fine-tuning de DistilCamemBERT (voir rapport, section « pistes »)."""
import json, os, pickle, numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from config import SEED, FICHES
from router_data import HUMAIN, HORS_PERIMETRE, HUMAIN_TEST
import ollama

CACHE = "router_model.pkl"
def _emb(texts):
    return np.array([ollama.embed(model="bge-m3", input=t)["embeddings"][0] for t in texts])

def build_train():
    fiches = json.load(open(FICHES, encoding="utf-8"))
    doc = [q for f in fiches for q in f["questions_type"]]
    X = doc + HUMAIN + HORS_PERIMETRE
    y = ["documentaire"] * len(doc) + ["humain"] * len(HUMAIN) + ["hors_perimetre"] * len(HORS_PERIMETRE)
    return X, y

def train():
    X, y = build_train()
    clf = LogisticRegression(max_iter=3000, C=10, class_weight="balanced", random_state=SEED)
    clf.fit(_emb(X), y)
    pickle.dump(clf, open(CACHE, "wb")); return clf

_clf = None
def route(question):
    global _clf
    if _clf is None:
        _clf = pickle.load(open(CACHE, "rb")) if os.path.exists(CACHE) else train()
    p = _clf.predict_proba(_emb([question]))[0]
    j = int(p.argmax()); return _clf.classes_[j], float(p[j])

def evaluate(test_csv="test_set_50.csv"):
    import csv
    rows = list(csv.DictReader(open(test_csv, encoding="utf-8")))
    # pièges = questions du domaine (documentaire) ; on évalue les 3 classes
    gold = [("documentaire" if r["type"] in ("documentaire", "piege") else r["type"], r["question"]) for r in rows]
    gold += [("humain", q) for q in HUMAIN_TEST]
    y_true = [g for g, _ in gold]; y_pred = [route(q)[0] for _, q in gold]
    labs = ["documentaire", "hors_perimetre", "humain"]
    print(classification_report(y_true, y_pred, labels=labs, digits=3))
    print(confusion_matrix(y_true, y_pred, labels=labs))
    for (g, q), p in zip(gold, y_pred):
        if g != p: print("ERREUR:", g, "->", p, "|", q)

if __name__ == "__main__":
    train(); evaluate()
