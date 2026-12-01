"""Interface Gradio du chatbot Eneo (RAG + routeur) avec bouton d'escalade humaine et journal anonymisé."""
import json, re, time, os
import gradio as gr
import pipeline

os.makedirs("logs", exist_ok=True)
def anonymize(t):
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", t)
    t = re.sub(r"(?:\+?237)?[\s.-]?\d(?:[\s.-]?\d){7,}", "[TEL]", t)
    return t
def log(entry):
    entry = {**entry, "q": anonymize(entry["q"]), "ts": int(time.time())}   # RGPD : pas de données personnelles
    open("logs/conversations.jsonl", "a", encoding="utf-8").write(json.dumps(entry, ensure_ascii=False) + "\n")

def _text(c):
    """Gradio 6 renvoie le contenu sous forme de blocs [{'text':..., 'type':'text'}] : on le remet en str."""
    if isinstance(c, str): return c
    if isinstance(c, dict): return str(c.get("text", ""))
    if isinstance(c, (list, tuple)): return " ".join(_text(x) for x in c)
    return str(c)

def chat(message, history):
    message = _text(message)
    hist = [{"role": h["role"], "content": _text(h["content"]).split("\n\n📄")[0].split("\n\n👤")[0]}
            for h in (history or [])[-4:] if isinstance(h, dict)]
    r = pipeline.respond(message, history=hist)
    txt = r["reponse"]
    if r["sources"]: txt += "\n\n📄 *Fiches consultées : " + ", ".join(r["sources"]) + "*"
    if r["escalade"]: txt += "\n\n👤 *Un conseiller humain peut prendre le relais (bouton ci-dessous).*"
    log({"q": message, "route": r["route"], "escalade": r["escalade"], "sources": r["sources"]})
    return txt

def humain(history):
    history = (history or []) + [{"role": "user", "content": "Je veux parler à un conseiller."},
        {"role": "assistant", "content": pipeline.MSG_HUMAIN + "\n\n(Demande d'escalade enregistrée.)"}]
    log({"q": "[bouton humain]", "route": "humain", "escalade": True, "sources": []})
    return history

with gr.Blocks(title="Assistant Eneo") as demo:
    gr.Markdown("## ⚡ Assistant virtuel Eneo\nPosez votre question sur votre compteur, facture, paiement, coupure… "
                "*Ne saisissez ni numéro de compteur, ni téléphone, ni données personnelles.*")
    try: bot = gr.Chatbot(type="messages", height=450)
    except TypeError: bot = gr.Chatbot(height=450)
    box = gr.Textbox(placeholder="Votre question…", show_label=False)
    with gr.Row():
        send = gr.Button("Envoyer", variant="primary"); h = gr.Button("👤 Parler à un humain")
    def submit(msg, hist):
        hist = hist or []
        ans = chat(msg, hist)
        return "", hist + [{"role": "user", "content": msg}, {"role": "assistant", "content": ans}]
    box.submit(submit, [box, bot], [box, bot]); send.click(submit, [box, bot], [box, bot]); h.click(humain, bot, bot)

if __name__ == "__main__":
    demo.launch()
