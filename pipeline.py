"""Chatbot complet : routeur -> (RAG | refus hors périmètre | escalade humaine)."""
from router import route
import rag

MSG_HUMAIN = ("Je vous mets en relation avec un conseiller Eneo. Vous pouvez aussi vous rendre en agence "
              "ou contacter le service client Eneo.")
MSG_HP = ("Je suis l'assistant d'Eneo : je ne peux répondre qu'aux questions sur l'électricité "
          "(compteur, facture, paiement, coupure, branchement, réclamation). Pouvez-vous reformuler ?")

def respond(question, history=None):
    label, conf = route(question)
    if history and label == "hors_perimetre" and len(question.split()) < 8:
        label = "documentaire"          # réponse courte dans un dialogue en cours (« oui », « non »...) : pas hors périmètre
    if label == "humain":
        return {"reponse": MSG_HUMAIN, "sources": [], "escalade": True, "route": label, "contexts": []}
    if label == "hors_perimetre":
        return {"reponse": MSG_HP, "sources": [], "escalade": True, "route": label, "contexts": []}
    r = rag.answer(question, history=history)
    r["route"] = label
    return r


def respond_stream(question, history=None):
    """Version « mot à mot » de respond() : produit (texte_partiel, résultat_final_ou_None)."""
    label, conf = route(question)
    if history and label == "hors_perimetre" and len(question.split()) < 8:
        label = "documentaire"
    if label in ("humain", "hors_perimetre"):
        msg = MSG_HUMAIN if label == "humain" else MSG_HP
        yield msg, {"reponse": msg, "sources": [], "escalade": True, "route": label, "contexts": []}
        return
    for txt, final in rag.answer_stream(question, history=history):
        if final is not None: final["route"] = label
        yield txt, final
