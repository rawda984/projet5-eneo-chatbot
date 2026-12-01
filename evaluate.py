"""Évaluation sur les 50 questions annotées : RAG vs baseline, escalade, robustesse, juge LLM + RAGAS (optionnel).
Usage :  python evaluate.py            (métriques + juge LLM)
         python evaluate.py --ragas    (ajoute RAGAS ; plus lent)"""
import csv, json, sys, time, re, statistics, os
os.makedirs("results", exist_ok=True)
CK = "results/checkpoint.jsonl"   # reprise possible si le script est interrompu
done = {}
if os.path.exists(CK):
    for l in open(CK, encoding="utf-8"): d = json.loads(l); done[d["id"]] = d
import ollama
from config import LLM_MODEL, SEED
import pipeline
from baseline import RulesBot

rows = list(csv.DictReader(open("test_set_50.csv", encoding="utf-8")))
bot = RulesBot("eneo_kb_sans_doublons.json")
norm = lambda s: re.sub(r"_DEBUT$", "", s or "").replace("_", " ")

def judge(question, answer, contexts):
    """Juge local (qwen2.5) : fidélité aux fiches et pertinence de la réponse, notes 0/1."""
    ctx = "\n---\n".join(contexts)[:6000]
    prompt = (f"FICHES:\n{ctx}\n\nQUESTION: {question}\n\nREPONSE:\n{answer}\n\n"
              'Réponds UNIQUEMENT en JSON: {"fidele": 0 ou 1, "pertinente": 0 ou 1}. '
              "fidele=1 si TOUTES les informations de la réponse (chiffres, numéros, démarches) figurent dans les fiches. "
              "pertinente=1 si la réponse traite bien la question posée ou demande une précision utile.")
    out = ollama.chat(model=LLM_MODEL, messages=[{"role": "user", "content": prompt}], format="json",
                      options={"temperature": 0, "seed": SEED})["message"]["content"]
    try: j = json.loads(out); return int(j["fidele"]), int(j["pertinente"])
    except Exception: return None, None

res = []
for r in rows:
    if r["id"] in done: res.append(done[r["id"]]); continue
    q = r["question"]; t0 = time.time()
    rag = pipeline.respond(q); dt = time.time() - t0
    b = bot.respond(q)
    attendue = r["fiche_attendue"]
    srcs = rag.get("sources", [])
    fid = per = None
    if rag.get("contexts"): fid, per = judge(q, rag["reponse"], rag["contexts"])
    res.append({"id": r["id"], "type": r["type"], "question": q, "fiche_attendue": attendue,
        "escalade_attendue": int(r["escalade_attendue"]), "rag_route": rag["route"], "rag_escalade": int(rag["escalade"]),
        "rag_sources": " | ".join(srcs), "rag_hit1": int(bool(attendue) and bool(srcs) and srcs[0] == norm(attendue)),
        "rag_hit3": int(bool(attendue) and norm(attendue) in srcs), "rag_reponse": rag["reponse"], "rag_s": round(dt, 1),
        "juge_fidele": fid, "juge_pertinente": per,
        "base_tag": b["tag"], "base_escalade": int(b["escalade"]),
        "base_hit1": int(bool(attendue) and bool(b["tag"]) and norm(b["tag"]) == norm(attendue)),
        "base_reponse": b["reponse"]})
    open(CK, "a", encoding="utf-8").write(json.dumps(res[-1], ensure_ascii=False) + "\n")
    print(r["id"], r["type"], "| RAG:", rag["route"], srcs[:1], "| base:", b["tag"])

csv_w = csv.DictWriter(open("results/resultats_par_question.csv", "w", encoding="utf-8", newline=""), fieldnames=list(res[0]))
csv_w.writeheader(); csv_w.writerows(res)

def mean(xs): xs = [x for x in xs if x is not None]; return round(sum(xs) / len(xs), 3) if xs else None
doc = [x for x in res if x["type"] == "documentaire"]; non = [x for x in res if x["type"] != "documentaire"]
S = {
 "n_questions": len(res),
 "RAG_hit@1 (30 communes)": mean(x["rag_hit1"] for x in doc),
 "RAG_hit@3 (30 communes)": mean(x["rag_hit3"] for x in doc),
 "BASELINE_hit@1 (30 communes)": mean(x["base_hit1"] for x in doc),
 "RAG_escalade_correcte (pièges+hors périmètre)": mean(x["rag_escalade"] == x["escalade_attendue"] for x in non),
 "BASELINE_escalade_correct (pièges+hors périmètre)": mean(x["base_escalade"] == x["escalade_attendue"] for x in non),
 "RAG_faux_escalades (questions documentaires)": mean(x["rag_escalade"] for x in doc),
 "BASELINE_faux_escalades (questions documentaires)": mean(x["base_escalade"] for x in doc),
 "RAG_taux_escalade_global": mean(x["rag_escalade"] for x in res),
 "BASELINE_taux_escalade_global": mean(x["base_escalade"] for x in res),
 "JUGE_fidelite_moyenne": mean(x["juge_fidele"] for x in res),
 "JUGE_pertinence_moyenne": mean(x["juge_pertinente"] for x in res),
 "latence_RAG_mediane_s": statistics.median(x["rag_s"] for x in res),
}
if "--ragas" in sys.argv:
    try:
        from ragas import evaluate as r_eval, EvaluationDataset
        from ragas.metrics import Faithfulness, ResponseRelevancy
        from ragas.llms import LangchainLLMWrapper
        from ragas.embeddings import LangchainEmbeddingsWrapper
        from langchain_ollama import ChatOllama, OllamaEmbeddings
        data = []
        for r, x in zip(rows, res):
            if x["rag_escalade"] == 0 and x["rag_reponse"]:
                full = pipeline.rag.answer(r["question"])
                data.append({"user_input": r["question"], "response": full["reponse"], "retrieved_contexts": full["contexts"]})
        ds = EvaluationDataset.from_list(data)
        llm = LangchainLLMWrapper(ChatOllama(model=LLM_MODEL, temperature=0))
        emb = LangchainEmbeddingsWrapper(OllamaEmbeddings(model="bge-m3"))
        sc = r_eval(ds, metrics=[Faithfulness(), ResponseRelevancy()], llm=llm, embeddings=emb)
        S["RAGAS"] = {k: round(float(v), 3) for k, v in sc._repr_dict.items()}
    except Exception as e:
        S["RAGAS"] = f"échec ({type(e).__name__}: {e}) -> utiliser le juge LLM"
json.dump(S, open("results/resume_metriques.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(S, ensure_ascii=False, indent=2))
