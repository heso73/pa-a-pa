#!/usr/bin/env python3
"""Contrôle avant publication : liens cassés et guides ou partenaire oubliés.
Lancer depuis la racine du dépôt : python3 scripts/controle.py (code 1 s'il manque quelque chose)."""
import glob, os, re, sys

def lire(f):
    return open(f, encoding='utf-8').read()

def liens(f):
    s = re.sub(r'<script.*?</script>', '', lire(f), flags=re.S)
    for h in re.findall(r'(?:href|src)="([^"]+)"', s):
        h = h.replace('https://heso73.github.io/pa-a-pa/', '/pa-a-pa/')
        if re.match(r'(https?:|mailto:|data:|tel:|//|javascript:|#|\$|\{)', h) or "'" in h:
            continue
        p = re.split(r'[#?]', h)[0]
        if not p:
            continue
        if p.startswith('/'):
            t = p.replace('/pa-a-pa/', '', 1).lstrip('/')
        else:
            t = os.path.join(os.path.dirname(f), p)
        t = os.path.normpath(t or '.')
        if os.path.isdir(t):
            t = os.path.normpath(os.path.join(t, 'index.html'))
        yield h, t

def renvoi(f):
    return 'http-equiv="refresh"' in lire(f)

pages = [f for f in glob.glob('**/*.html', recursive=True)
         if not os.path.basename(f).startswith('google') and not renvoi(f)]
problemes = [f'lien cassé : {f} -> {h}' for f in pages for h, t in liens(f) if not os.path.exists(t)]

def doivent_etre_sur(accueil, motifs):
    presents = {t for _, t in liens(accueil)}
    for motif in motifs:
        for g in glob.glob(motif, recursive=True):
            if g not in presents and not renvoi(g):
                problemes.append(f'guide absent de {accueil} : {g}')

# Guides France : à la racine et sous guides/
hors_guides = {'index.html', 'confidentialite.html'}
doivent_etre_sur('index.html', ['guides/*/index.html'])
accueil = {t for _, t in liens('index.html')}
problemes += [f'guide absent de index.html : {f}' for f in pages
              if '/' not in f and f not in hors_guides and f not in accueil]
# Guides Caraïbe (anglais et espagnol)
doivent_etre_sur('caribbean/index.html', ['caribbean/guides/*/index.html', 'caribbean/es/guias/*/index.html'])

# Aucun guide orphelin, quel que soit l'espace
vus, file = {'index.html'}, ['index.html']
while file:
    for _, t in liens(file.pop()):
        if t.endswith('.html') and os.path.exists(t) and t not in vus:
            vus.add(t)
            file.append(t)
problemes += [f'guide inatteignable : {f}' for f in pages if re.search(r'gui(des|as)/', f) and f not in vus]

# Pages pays World : une par pays, avec tous ses guides
for d in glob.glob('world/*/guides'):
    hub = os.path.dirname(d) + '/index.html'
    if os.path.exists(hub):
        doivent_etre_sur(hub, [d + '/*/index.html'])
    else:
        problemes.append(f'page pays absente : {hub} (lancer scripts/pages_pays.py)')

# Pages françaises qui parlent beaucoup de micro-entreprise : lien partenaire attendu
for f in glob.glob('*.html') + glob.glob('guides/*/index.html'):
    s = lire(f)
    if len(re.findall(r'(?:micro|auto)-entrepr', s, re.I)) >= 4 and 'indy.fr' not in s and 'urls.fr' not in s:
        problemes.append(f'partenaire Indy absent : {f}')

print('\n'.join(problemes) or f'Rien à signaler ({len(pages)} pages).')
sys.exit(1 if problemes else 0)
