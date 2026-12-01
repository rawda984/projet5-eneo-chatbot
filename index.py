"""Construit l'index vectoriel Chroma : 1 fiche = 1 document."""
import json, re, chromadb, ollama
from config import *

# Les placeholders du JSON d'origine ne sont pas renseignés : on les remplace
# par des formulations neutres pour que le bot ne cite pas "[numéro ...]" tel quel.
REPL = [
    (r"\[numéro d'urgence technique Eneo\]", "le service d'urgence technique d'Eneo"),
    (r"\[numéro du service technique Eneo\]", "le service technique d'Eneo"),
    (r"\[numéro du service client Eneo\]", "le service client d'Eneo"),
    (r"\[numéro de téléphone Eneo\]", "le service client d'Eneo"),
    (r"\[Numéro WhatsApp\]", "le canal WhatsApp d'Eneo"),
    (r"\[Insérer le lien direct vers la page des tarifs\]", "la page des tarifs du site d'Eneo"),
    (r"\[X jours\]", "quelques jours"),
]
def clean(t):
    for a, b in REPL: t = re.sub(a, b, t)
    return re.sub(r"\[[^\]]*\]", lambda m: m.group(0) if m.group(0).startswith("[Choix") else "", t)

def embed(texts):
    return [ollama.embed(model=EMBED_MODEL, input=t)["embeddings"][0] for t in texts]

if __name__ == "__main__":
    fiches = json.load(open(FICHES, encoding="utf-8"))
    client = chromadb.PersistentClient(CHROMA_DIR)
    try: client.delete_collection(COLLECTION)
    except Exception: pass
    col = client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})
    B = 16
    for s in range(0, len(fiches), B):
        b = fiches[s:s+B]
        docs = [clean(f["texte"]) for f in b]
        col.add(ids=[f["id"] for f in b], documents=docs, embeddings=embed(docs),
                metadatas=[{"titre": f["titre"]} for f in b])
        print(f"{min(s+B, len(fiches))}/{len(fiches)}")
    print("Index prêt :", col.count(), "fiches")
