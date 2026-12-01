"""Aplatit l'arbre de dialogue Eneo en fiches autonomes (une par intent *_DEBUT)."""
import json, re, sys, collections
SRC = sys.argv[1] if len(sys.argv) > 1 else 'eneo_kb_sans_doublons.json'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'fiches.json'
intents = json.load(open(SRC, encoding='utf-8'))['intents']
by_tag = {i['tag']: i for i in intents}
setters = collections.defaultdict(list)   # contexte -> noeuds qui l'ouvrent
branches = collections.defaultdict(list)  # contexte -> noeuds qui en dépendent
for i in intents:
    if i.get('context_filter_set'): setters[i['context_filter_set']].append(i['tag'])
    if isinstance(i.get('context_filter'), str): branches[i['context_filter']].append(i['tag'])

def text_of(i):
    out = []
    for r in i['responses']:
        if isinstance(r, dict):
            out.append(r['content']); opts = r.get('options') or []
            if opts: out.append('[Choix proposés : ' + ' | '.join(opts) + ']')
        else: out.append(r)
    return '\n'.join(out)

def render(tag, depth, seen):
    i = by_tag[tag]; ind = '  ' * depth
    lines = [f"{ind}- ({'Réponse' if depth else 'Question'}) {text_of(i).strip()}".replace('\n', '\n' + ind + '  ')]
    ctx = i.get('context_filter_set')
    if ctx:
        for b in branches.get(ctx, []):
            if b in seen: continue
            seen.add(b); bi = by_tag[b]
            trig = bi['patterns'][0] if bi['patterns'] else bi['tag']
            lines.append(f"{ind}  * Si l'utilisateur répond « {trig} » :")
            lines.append(render(b, depth + 2, seen))
    return '\n'.join(lines)

fiches = []
for i in intents:
    if not i['tag'].endswith('_DEBUT') and not (i['tag'] == 'Compteur_dangereux_URGENCE'): continue
    seen = {i['tag']}
    body = render(i['tag'], 0, seen)
    title = re.sub(r'_DEBUT$', '', i['tag']).replace('_', ' ')
    fiches.append({'id': i['tag'], 'titre': title, 'description': i.get('description', ''),
                   'questions_type': i['patterns'], 'tags_inclus': sorted(seen),
                   'texte': f"FICHE : {title}\n{i.get('description','')}\nExemples de questions : " + ' ; '.join(i['patterns'][:4]) + "\n\n" + body})
used = {t for f in fiches for t in f['tags_inclus']}
orphans = [i['tag'] for i in intents if i['tag'] not in used]
# les orphelins sont gardés comme mini-fiches (small talk, hors périmètre, etc.)
for t in orphans:
    i = by_tag[t]
    fiches.append({'id': t, 'titre': t.replace('_', ' '), 'description': i.get('description', ''),
                   'questions_type': i['patterns'], 'tags_inclus': [t],
                   'texte': f"FICHE : {t.replace('_',' ')}\nExemples : " + ' ; '.join(i['patterns'][:4]) + "\n" + text_of(i)})
json.dump(fiches, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(fiches), 'fiches dont', len(orphans), 'orphelines;', len(used), 'intents couverts par les arbres')
