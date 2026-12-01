"""RAGAS (fidélité + pertinence de la réponse) sur un sous-ensemble, avec juge local Ollama.
Lent sur CPU : on évalue N questions documentaires seulement (N=8 par défaut).
Usage : python ragas_eval.py [N]"""
import csv, json, sys, os
from config import LLM_MODEL
import rag

N = int(sys.argv[1]) if len(sys.argv) > 1 else 8
rows = [r for r in csv.DictReader(open("test_set_50.csv", encoding="utf-8")) if r["type"] == "documentaire"][::max(1, 30 // N)][:N]
os.makedirs("results", exist_ok=True)
data = []
for r in rows:
    a = rag.answer(r["question"])
    data.append({"user_input": r["question"], "response": a["reponse"], "retrieved_contexts": a["contexts"]})
    print("réponse générée :", r["id"], flush=True)
json.dump(data, open("results/ragas_entrees.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

from ragas import evaluate, EvaluationDataset
from ragas.metrics import Faithfulness, ResponseRelevancy
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_ollama import ChatOllama, OllamaEmbeddings
llm = LangchainLLMWrapper(ChatOllama(model=LLM_MODEL, temperature=0))
emb = LangchainEmbeddingsWrapper(OllamaEmbeddings(model="bge-m3"))
sc = evaluate(EvaluationDataset.from_list(data), metrics=[Faithfulness(), ResponseRelevancy()], llm=llm, embeddings=emb)
df = sc.to_pandas(); df.to_csv("results/ragas_par_question.csv", index=False, encoding="utf-8")
moy = {c: round(float(df[c].mean()), 3) for c in df.columns if df[c].dtype.kind == "f"}
json.dump(moy, open("results/ragas_resume.json", "w", encoding="utf-8"), indent=2)
print("RAGAS (moyennes sur", len(data), "questions) :", moy)
