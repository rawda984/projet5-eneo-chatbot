SEED = 42
FICHES = "fiches.json"
CHROMA_DIR = "chroma_db"
COLLECTION = "eneo_fiches"
EMBED_MODEL = "bge-m3"
import os
LLM_MODEL = os.getenv("ENEO_LLM") or "qwen2.5:7b"   # modèle plus petit possible : qwen2.5:3b
TOP_K = 3
# Seuil de distance cosinus au-delà duquel on considère qu'aucune fiche ne répond (-> escalade)
MAX_DISTANCE = 0.55
