#!/usr/bin/env python3
"""Génère world/<pays>/index.html à partir des guides du pays. Relancer après tout nouveau guide."""
import glob, html, re, datetime

B = 'https://heso73.github.io/pa-a-pa/'
NOMS = {'united-arab-emirates': 'United Arab Emirates', 'united-kingdom': 'United Kingdom',
        'united-states': 'United States', 'new-zealand': 'New Zealand', 'saudi-arabia': 'Saudi Arabia',
        'south-africa': 'South Africa', 'sri-lanka': 'Sri Lanka',
        'fr': 'Guides en français'}

def nom_de(p):
    return NOMS.get(p, p.title())

def un(motif, s):
    return re.search(motif, s, re.S).group(1)

urls = []
for d in sorted(glob.glob('world/*/guides')):
    pays = d.split('/')[1]
    nom = nom_de(pays)
    le = 'the ' if pays.startswith('united-') or pays in ('netherlands', 'philippines') else ''
    items, style = [], None
    for g in sorted(glob.glob(d + '/*/index.html')):
        s = open(g, encoding='utf-8').read()
        style = style or un(r'(<style>.*?</style>)', s)
        calc = ' <strong>With calculator.</strong>' if 'class="box calc"' in s else ''
        resume = un(r'<meta name="description" content="(.*?)">', s)
        items.append(f'<li><a href="guides/{g.split("/")[3]}/">{un(r"<h1>(.*?)</h1>", s)}</a><p>{resume}{calc}</p></li>')
    liste_guides = '\n'.join(items)
    titre = f'Starting a business in {le}{nom}: guides and calculators'
    desc = html.escape(f'Free small business guides for {le}{nom}: tax thresholds and deadlines from official sources, with calculators.')
    url = f'{B}world/{pays}/'
    if pays == 'fr':
        titre = 'Créer son entreprise : guides et calculateurs en français'
        desc = html.escape('Guides gratuits en français pour créer son entreprise : seuils fiscaux d’après les sources officielles, avec calculateurs.')
    urls.append(url)
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#061440">
<title>{titre} | Pa a Pa, test your business idea</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-snippet:-1">
<meta property="og:title" content="{titre}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{B}caribbean/icons/og-en.png">
<link rel="icon" type="image/png" sizes="192x192" href="../../caribbean/icons/icon-192.png">
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
{style}
<script src="../../stats.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap"><a class="brand" href="../">Pa a Pa World</a><a class="btn small" href="../">All countries</a></div></header>
<main class="wrap" id="main">
<p class="crumbs"><a href="../">Pa a Pa World</a> › {nom}</p>
<h1>{titre}</h1>
<div class="related"><strong>Guides for {le}{nom}</strong><ul>
{liste_guides}
</ul></div>
<div class="next"><h2>Test your project</h2><ul>
<li><a href="../tools/viability-report/">Viability report: will your idea pay your bills?</a></li>
<li><a href="../tools/break-even-calculator/">Break-even calculator</a></li>
<li><a href="../tools/price-and-margin-calculator/">Price and margin calculator</a></li>
<li><a href="../tools/sales-tracker/">Sales tracker with tax threshold alert</a></li>
</ul></div>
</main>
<footer><div class="wrap"><p>Figures are planning estimates, not accounting, tax or legal advice.</p><p><a href="../">Pa a Pa World</a> · <a href="../about/">About and method</a> · <a href="../about/#privacy">Privacy</a></p></div></footer>
</body>
</html>
'''
    if pays == 'fr':
        for a, b in (('<html lang="en">', '<html lang="fr">'), ('Skip to content', 'Aller au contenu'), ('With calculator.', 'Avec calculateur.'), ('All countries', 'Tous les pays'),
                     ('› Guides en français</p>', '› En français</p>'), ('Guides for Guides en français', 'Les guides'),
                     ('Test your project</h2>', 'Testez votre projet</h2>'),
                     ('../tools/viability-report/">Viability report: will your idea pay your bills?', 'outils/rapport-de-viabilite/">Rapport de viabilité : votre idée vous fera-t-elle vivre ?'),
                     ('../tools/break-even-calculator/">Break-even calculator', 'outils/calculateur-seuil-de-rentabilite/">Seuil de rentabilité'),
                     ('../tools/price-and-margin-calculator/">Price and margin calculator', 'outils/calculateur-prix-et-marge/">Prix et marge'),
                     ('../tools/sales-tracker/">Sales tracker with tax threshold alert', 'outils/suivi-des-ventes-avec-alerte/">Suivi des ventes avec alerte de seuil'),
                     ('Figures are planning estimates, not accounting, tax or legal advice.', 'Les chiffres sont des estimations, pas un conseil comptable, fiscal ou juridique.'),
                     ('About and method', 'Méthode'), ('>Privacy<', '>Confidentialité<')):
            page = page.replace(a, b)
    open(f'world/{pays}/index.html', 'w', encoding='utf-8').write(page)

for f in ('sitemap.xml', 'sitemap-main.xml', 'sitemap-pages.xml'):
    s = open(f, encoding='utf-8').read()
    ajout = ''.join(f'  <url><loc>{u}</loc><lastmod>{datetime.date.today()}</lastmod></url>\n'
                    for u in urls if f'<loc>{u}</loc>' not in s)
    open(f, 'w', encoding='utf-8').write(s.replace('</urlset>', ajout + '</urlset>'))

# Liens depuis l'accueil World
f = 'world/index.html'
s = open(f, encoding='utf-8').read()
liens = ' · '.join(f'<a href="{p}/">{nom_de(p)}</a>' for p in (u.split('/')[-2] for u in urls))
bloc = f'<p id="country-pages">{liens}</p>'
if 'id="country-pages"' in s:
    s = re.sub(r'<p id="country-pages">.*?</p>', bloc, s)
else:
    s = s.replace('<h2>Guides by country</h2>\n', '<h2>Guides by country</h2>\n' + bloc + '\n')
open(f, 'w', encoding='utf-8').write(s)
print(len(urls), 'pages pays')
