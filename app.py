"""Interface Gradio du chatbot Eneo : RAG + routeur, réponses en direct, bouton d'escalade humaine, journal anonymisé."""
import inspect, json, os, re, time
import gradio as gr
import pipeline

os.makedirs("logs", exist_ok=True)

# ---------- RGPD : journal anonymisé ----------
def anonymize(t):
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", t)
    t = re.sub(r"(?:\+?237)?[\s.-]?\d(?:[\s.-]?\d){7,}", "[TEL]", t)
    return t

def log(entry):
    entry = {**entry, "q": anonymize(entry["q"]), "ts": int(time.time())}   # pas de données personnelles
    open("logs/conversations.jsonl", "a", encoding="utf-8").write(json.dumps(entry, ensure_ascii=False) + "\n")

def _text(c):
    """Gradio renvoie parfois le contenu sous forme de blocs [{'text':..., 'type':'text'}] : on le remet en str."""
    if isinstance(c, str): return c
    if isinstance(c, dict): return str(c.get("text", ""))
    if isinstance(c, (list, tuple)): return " ".join(_text(x) for x in c)
    return str(c)

# ---------- Apparence ----------
EXEMPLES = [
    "Mon compteur affiche erreur 24",
    "Je n'ai pas reçu mon code de recharge",
    "On m'a coupé le courant alors que j'ai payé",
    "Ma facture est en double ce mois-ci",
    "Je n'arrive pas à me connecter à mon compte",
    "Le sceau de mon compteur est cassé",
]

CSS = """
.gradio-container {max-width: 1100px !important; margin: auto;}
.eneo-banner {background: linear-gradient(120deg, #0b3d91 0%, #1f6feb 100%); color: #fff;
  border-radius: 16px; padding: 22px 28px; margin-bottom: 12px;}
.eneo-banner h1, .eneo-banner p {color: #fff !important;}
.eneo-banner h1 {margin: 0 0 4px 0; font-size: 1.7rem;}
.eneo-banner p {margin: 0; opacity: .92; font-size: .98rem;}
.eneo-side {border: 1px solid var(--border-color-primary); border-radius: 14px; padding: 14px;}
.eneo-side h3 {margin: 0 0 8px 0; font-size: 1rem;}
.eneo-note {font-size: .82rem; opacity: .8; line-height: 1.35;}
.eneo-human, .eneo-human button {background: #f5a623 !important; color: #1b1b1b !important; font-weight: 600; border: none !important;}
.eneo-foot {text-align: center; font-size: .8rem; opacity: .7; margin-top: 8px;}
"""

def _theme():
    return gr.themes.Soft(primary_hue="blue", secondary_hue="amber", neutral_hue="slate",
                          font=["Inter", "system-ui", "sans-serif"]).set(button_primary_background_fill="#1f6feb")

def _supports(fn, name):
    try: return name in inspect.signature(fn).parameters
    except (TypeError, ValueError): return False

# Gradio 5 : theme/css dans Blocks ; Gradio 6 : theme/css dans launch()
_blocks_kw = {"title": "Assistant Eneo"}
_launch_kw = {}
for k, v in (("theme", _theme()), ("css", CSS)):
    (_blocks_kw if _supports(gr.Blocks.__init__, k) else _launch_kw)[k] = v

PLACEHOLDER = ("### Bonjour 👋\nJe suis l'assistant virtuel d'Eneo. Décrivez votre problème "
               "(compteur, facture, paiement, coupure, branchement, réclamation) ou choisissez une question fréquente.")

with gr.Blocks(**_blocks_kw) as demo:
    gr.HTML("<div class='eneo-banner'><h1>⚡ Assistant virtuel Eneo</h1>"
            "<p>Réponses fondées sur les fiches d'assistance, avec les sources consultées. "
            "Un conseiller humain reste disponible à tout moment.</p></div>")
    with gr.Row():
        with gr.Column(scale=3):
            cb_kw = dict(height=520, label="Conversation", placeholder=PLACEHOLDER, show_copy_button=True)
            if not _supports(gr.Chatbot.__init__, "show_copy_button"): cb_kw.pop("show_copy_button")
            if _supports(gr.Chatbot.__init__, "type"): cb_kw["type"] = "messages"
            bot = gr.Chatbot(**cb_kw)
            with gr.Row():
                box = gr.Textbox(placeholder="Posez votre question…", show_label=False, scale=6)
                send = gr.Button("Envoyer", variant="primary", scale=1)
        with gr.Column(scale=1, elem_classes="eneo-side"):
            gr.Markdown("### Questions fréquentes")
            ex_buttons = [gr.Button(q, size="sm") for q in EXEMPLES]
            gr.Markdown("### Besoin d'une personne ?")
            human = gr.Button("👤 Parler à un conseiller", elem_classes="eneo-human")
            gr.HTML("<p class='eneo-note'>🔒 Ne saisissez ni téléphone, ni numéro de compteur, ni autre donnée "
                    "personnelle. Les échanges sont journalisés de façon anonymisée.</p>")
    gr.HTML("<p class='eneo-foot'>Assistant automatique : il peut se tromper. Pour une situation dangereuse "
            "(compteur qui chauffe, étincelles), contactez immédiatement le service d'urgence technique d'Eneo.</p>")

    def submit(msg, hist):
        msg = _text(msg); hist = hist or []
        if not msg.strip():
            yield "", hist; return
        base = hist + [{"role": "user", "content": msg}]
        h = [{"role": m["role"], "content": _text(m["content"]).split("\n\n📄")[0].split("\n\n👤")[0]}
             for m in hist[-4:] if isinstance(m, dict)]
        yield "", base + [{"role": "assistant", "content": "⏳ Recherche dans les fiches…"}]
        final = None
        for txt, final in pipeline.respond_stream(msg, history=h):
            yield "", base + [{"role": "assistant", "content": txt or "⏳ …"}]
        txt = final["reponse"]
        if final["sources"]: txt += "\n\n📄 *Fiches consultées : " + ", ".join(final["sources"]) + "*"
        if final["escalade"]: txt += "\n\n👤 *Un conseiller humain peut prendre le relais (bouton « Parler à un conseiller »).*"
        log({"q": msg, "route": final["route"], "escalade": final["escalade"], "sources": final["sources"]})
        yield "", base + [{"role": "assistant", "content": txt}]

    def to_human(hist):
        log({"q": "[bouton humain]", "route": "humain", "escalade": True, "sources": []})
        return (hist or []) + [{"role": "user", "content": "Je veux parler à un conseiller."},
                               {"role": "assistant", "content": pipeline.MSG_HUMAIN + "\n\n*(Demande d'escalade enregistrée.)*"}]

    box.submit(submit, [box, bot], [box, bot])
    send.click(submit, [box, bot], [box, bot])
    for b, q in zip(ex_buttons, EXEMPLES):
        b.click(lambda q=q: q, None, box).then(submit, [box, bot], [box, bot])
    human.click(to_human, bot, bot)

if __name__ == "__main__":
    demo.launch(**_launch_kw)
