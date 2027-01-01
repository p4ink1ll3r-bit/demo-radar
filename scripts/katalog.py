"""Baut katalog/: Verzeichnis aller Steam-Demos fuer die Suche im Reiter "Eigene Liste".
index.json  [[demo-id, titel, hauptspiel-id oder 0, titelbild, sprachen], ...]
00.json ... 99.json  Details je Demo (Fach = demo-id // 10 % 100)
ids.json    alle verfuegbaren Demo-IDs als Abstaende, damit die Seite Topf und Eigene Liste pruefen kann
Nimmt ausserdem Demos aus data.js, die es auf Steam nicht mehr gibt, und haengt dort an jede Zeile die Sprachen:
'de', 'en', 'de,en' oder '' (weder noch). Danach filtert der Reiter Entdecken. Macht die Demo keine Sprachangabe, zaehlt das Hauptspiel.
Verfuegbar heisst: Demo ist sichtbar, das Hauptspiel ist in Deutschland sichtbar und fuehrt die Demo noch auf.
Aufruf: python scripts/katalog.py (nach update.py)"""
import json, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'katalog')
DATA = os.path.join(ROOT, 'data.js')
CTX = {'language': 'german', 'country_code': 'DE', 'steam_realm': 1}
# Steam liefert hier nur Tags; diese Tags sind zugleich Genres (Namen wie in data.js)
GENRES = {19: 'Action', 21: 'Abenteuer', 9: 'Strategie', 122: 'Rollenspiel', 599: 'Simulationen', 597: 'Gelegenheitsspiele',
          701: 'Sport', 699: 'Rennspiele', 128: 'MMO', 492: 'Indie'}

def get(url, data=None, tries=5):
    for i in range(tries):
        cmd = ['curl', '-s', '--compressed', '-m', '90', '-w', '\n%{http_code}', url]
        if data: cmd += ['-G', '--data-urlencode', 'input_json=' + json.dumps(data)]
        body, _, code = subprocess.run(cmd, capture_output=True).stdout.decode('utf-8', 'replace').rpartition('\n')
        if code == '200':
            try: return json.loads(body)
            except ValueError: pass
        time.sleep(60 if code == '429' else 5 * (i + 1))
    raise SystemExit(f'Steam nicht erreichbar: {url} (HTTP {code})')

def api(method, data):
    return get(f'https://api.steampowered.com/{method}/v1/', {'context': CTX, **data})['response']

def header(x):
    """Pfad des Titelbilds ab .../steam/apps/"""
    a = x.get('assets') or {}
    return f"{x['appid']}/{a['header']}" if a.get('header') else ''

WANT = {'include_related_items': True, 'include_supported_languages': True, 'include_assets': True, 'include_basic_info': True, 'include_screenshots': True, 'include_trailers': True}

def items(ids, want):
    """{id: Eintrag} fuer alle ids; Steam antwortet auch fuer entfernte Spiele (success != 1)"""
    ids = list(ids)
    def part(l): return api('IStoreBrowseService/GetItems', {'ids': [{'appid': i} for i in l], 'data_request': want}).get('store_items', [])
    with ThreadPoolExecutor(4) as ex:
        out = {x['id']: x for l in ex.map(part, [ids[i:i + 200] for i in range(0, len(ids), 200)]) for x in l}
    if len(out) < len(ids): raise SystemExit(f'Steam hat nur {len(out)} von {len(ids)} Spielen beantwortet, nichts geaendert')
    return out

def parent(x): return (x.get('related_items') or {}).get('parent_appid') or 0
def ok(x): return x.get('success') == 1 and bool(x.get('visible')) and bool(x.get('name'))
def lists(g, i):
    rel = g.get('related_items') or {}
    return i in rel.get('demo_appid', []) or any(d['appid'] == i for d in rel.get('demos', []))

# 1) alle Demos
demos, start, total = {}, 0, 1
while start < total:
    r = api('IStoreQueryService/Query', {'query_name': 'demos', 'query': {'start': start, 'count': 1000, 'sort': 2, 'filters': {'type_filters': {'include_demos': True}}},
        'data_request': {**WANT, 'include_tag_count': 20, 'include_release': True, 'include_platforms': True}})
    total = r['metadata']['total_matching_records']
    for x in r.get('store_items', []):
        if ok(x): demos[x['appid']] = x
    start += 1000; time.sleep(.3)
print('Demos', len(demos), 'von', total, flush=True)
if len(demos) < total * .98: raise SystemExit('Liste unvollstaendig, nichts geaendert')

# 2) Sammlung (data.js): was in der Liste oben fehlt, einzeln nachfragen
head, rest = open(DATA).read().split('\n];\n', 1)
rows = json.loads(head.removeprefix('window.DEMOS=') + ']')
extra = {i: x for i, x in items({int(r[0]) for r in rows} - set(demos), {'include_related_items': True, 'include_supported_languages': True}).items() if ok(x)}

# 3) Hauptspiele: dort liegen Bilder und Trailer, und nur dort steht, ob es die Demo noch gibt
games = items({p for x in [*demos.values(), *extra.values()] if (p := parent(x))}, WANT)
def available(i, x): return not parent(x) or (ok(games[parent(x)]) and lists(games[parent(x)], i))
demos = {i: x for i, x in demos.items() if available(i, x)}
good = set(demos) | {i for i, x in extra.items() if available(i, x)}
print('Verfuegbar', len(good), flush=True)
def langs(x):
    have = x.get('supported_languages') or games.get(parent(x), {}).get('supported_languages') or []
    have = {l.get('elanguage') for l in have if l.get('supported')}
    return ','.join(k for n, k in ((1, 'de'), (0, 'en')) if n in have)
keep = [r[:7] + [langs(demos.get(int(r[0])) or extra[int(r[0])])] for r in rows if int(r[0]) in good]
if len(keep) < len(rows) * .8: raise SystemExit('Ungewoehnlich viele Demos fehlen, nichts geaendert')
if sum('en' in r[7] for r in keep) < len(keep) * .5: raise SystemExit('Sprachangaben fehlen, nichts geaendert')

js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
def write(name, rows, a, b):  # eine Zeile je Demo, damit Git nur Aenderungen speichert
    with open(os.path.join(OUT, name), 'w') as f: f.write(a + '\n' + ',\n'.join(rows) + '\n' + b + '\n')
os.makedirs(OUT, exist_ok=True)
with open(DATA, 'w') as f: f.write('window.DEMOS=[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in keep) + '\n];\n' + rest)
print('Sammlung:', len(rows) - len(keep), 'entfernt,', len(keep), 'bleiben, davon', sum('en' in r[7] for r in keep), 'mit Englisch,', sum('de' in r[7] for r in keep), 'mit Deutsch')

ids = sorted(good)
with open(os.path.join(OUT, 'ids.json'), 'w') as f: f.write(js([b - a for a, b in zip([0] + ids, ids)]) + '\n')

# 4) Verzeichnis neu schreiben
tags = {t['tagid']: t['name'] for t in get('https://store.steampowered.com/tagdata/populartags/german')}
index, parts = [], [{} for _ in range(100)]
for i, x in sorted(demos.items()):
    gid = parent(x)
    g = games.get(gid) or {}
    def pick(f): return f(g) or f(x)
    info = lambda k: lambda y: (y.get('basic_info') or {}).get(k)
    shots = pick(lambda y: [s['filename'].split('?')[0].removeprefix('steam/apps/') for s in (y.get('screenshots') or {}).get('all_ages_screenshots', [])[:6]])
    movie = None
    for t in pick(lambda y: (y.get('trailers') or {}).get('highlights')) or []:
        hls = next((a['cdn_path'] for a in t.get('adaptive_trailers', []) if a['encoding'] == 'hls_h264'), None)
        if hls: movie = [t.get('screenshot_medium', ''), hls]; break
    tids = [t['tagid'] for t in x.get('tags', [])]
    rel = (x.get('release') or {}).get('steam_release_date')
    pf = x.get('platforms') or {}
    index.append([i, x['name'], gid, pick(header), langs(x)])
    parts[i // 10 % 100][i] = {
        'd': datetime.fromtimestamp(rel, ZoneInfo('Europe/Berlin')).strftime('%Y-%m-%d') if rel else '',
        't': [tags[t] for t in tids if t in tags][:5], 'g': [n for t, n in GENRES.items() if t in tids],
        'p': ''.join(c for c, k in (('w', 'windows'), ('m', 'mac'), ('l', 'steamos_linux')) if pf.get(k)),
        'b': pick(info('short_description')) or '', 'v': [d['name'] for d in pick(info('developers')) or []][:3], 's': shots or [], 'm': movie}
write('index.json', [js(r) for r in index], '[', ']')
for n, p in enumerate(parts): write(f'{n:02d}.json', [f'"{k}":{js(v)}' for k, v in p.items()], '{', '}')
print('Fertig:', len(index), 'Demos,', len(games), 'Hauptspiele')
