"""Remet les liens officiels sur les pages après une génération (idempotent).
Les données sont dans official_links.json. Pour changer un lien : modifier ce fichier."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def guard():
    """Les pages ont été complétées à la main depuis leur génération :
    relancer un générateur effacerait ces ajouts."""
    if '--forcer' not in sys.argv:
        sys.exit('Arrêt : ce générateur écraserait des ajouts faits sur les pages. '
                 'Relancer avec --forcer seulement après les avoir reportés, puis vérifier git diff.')

def apply():
    with open(os.path.join(ROOT, 'tools', 'official_links.json'), encoding='utf-8') as f:
        data = json.load(f)
    for page, d in data.items():
        path = os.path.join(ROOT, page)
        if not os.path.exists(path):
            continue
        with open(path, encoding='utf-8', newline='') as f:
            old = s = f.read()
        if d.get('single_date'):
            s = re.sub(r'Figures last checked on \d+ \w+ \d{4} against [^<]*?\. (Confirm)', r'\1', s)
        for cls, block in d['blocks'].items():
            if 'class="%s"' % cls in s:
                continue
            i = s.rfind('</main>')
            if i < 0:
                i = s.rfind('<footer')
            if i >= 0:
                s = s[:i] + block + '\n' + s[i:]
        if s != old:
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(s)

if __name__ == '__main__':
    apply()
