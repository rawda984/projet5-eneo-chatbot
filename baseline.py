"""Baseline « Rasa-like » : NLU par intents (lemmatisation + TF-IDF + régression logistique)
+ politique de dialogue à base de règles (context_filter / context_filter_set), sans génération.
Reproduit à la main l'architecture NLU + règles de Rasa / Dialogflow."""
import json, re, random, string
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from config import SEED
random.seed(SEED); np.random.seed(SEED)

try:
    import spacy
    _nlp = spacy.load("fr_core_news_sm", disable=["parser", "ner"])
except Exception:           # le lemmatizer est optionnel : on retombe sur le texte nettoyé
    _nlp = None

def preprocess(t):
    t = t.lower()
    t = re.sub(r"\d+", "", t)
    t = t.replace("'", " ").replace("’", " ")
    t = "".join(c for c in t if c not in set(string.punctuation) - {"-"})
    t = re.sub(r"\s+", " ", t).strip()
    return " ".join(tok.lemma_ for tok in _nlp(t)) if _nlp else t

def _resp_text(i):
    r = random.choice(i["responses"])
    return r["content"] if isinstance(r, dict) else r

class RulesBot:
    SEUIL = 0.10

    def __init__(self, path="eneo_kb_sans_doublons.json"):
        self.intents = json.load(open(path, encoding="utf-8"))["intents"]
        self.by_tag = {i["tag"]: i for i in self.intents}
        X, y = [], []
        for i in self.intents:
            for p in i["patterns"]:
                X.append(preprocess(p)); y.append(i["tag"])
        self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)
        self.clf = LogisticRegression(max_iter=2000, C=20, random_state=SEED)
        self.clf.fit(self.vec.fit_transform(X), y)
        self.classes = list(self.clf.classes_)
        # partition des classes selon le contexte exigé
        self.root = np.array([self.by_tag[c].get("context_filter") is None for c in self.classes])
        self.ctx = np.array([self.by_tag[c].get("context_filter") for c in self.classes], dtype=object)

    def predict(self, text, context=None):
        p = self.clf.predict_proba(self.vec.transform([preprocess(text)]))[0]
        mask = (self.ctx == context) if context else self.root
        if not mask.any(): mask = self.root           # contexte inconnu -> retour à la racine
        p = np.where(mask, p, 0)
        j = int(p.argmax()); s = float(p[j] / max(p.sum(), 1e-9))
        return self.classes[j], s

    def respond(self, text, context=None):
        tag, score = self.predict(text, context)
        if score < self.SEUIL:
            return {"reponse": "Désolé, je n'ai pas compris. Pouvez-vous reformuler ?", "tag": None,
                    "score": score, "context": None, "escalade": True}
        i = self.by_tag[tag]
        return {"reponse": _resp_text(i), "tag": tag, "score": score,
                "context": i.get("context_filter_set"), "escalade": False}

if __name__ == "__main__":
    import sys
    bot = RulesBot()
    print(bot.respond(" ".join(sys.argv[1:]) or "Mon compteur affiche erreur 24"))
