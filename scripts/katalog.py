"""Baut katalog/: Verzeichnis aller Steam-Demos fuer die Suche im Reiter "Eigene Liste".
index.json  [[demo-id, titel, hauptspiel-id oder 0, titelbild], ...]
00.json ... 99.json  Details je Demo (Fach = demo-id // 10 % 100)
Aufruf: python scripts/katalog.py"""
import json, os, subprocess, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'katalog')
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

tags = {t['tagid']: t['name'] for t in get('https://store.steampowered.com/tagdata/populartags/german')}

# 1) alle Demos
demos, start, total = {}, 0, 1
while start < total:
    r = api('IStoreQueryService/Query', {'query_name': 'demos', 'query': {'start': start, 'count': 1000, 'sort': 2, 'filters': {'type_filters': {'include_demos': True}}},
        'data_request': {'include_assets': True, 'include_tag_count': 20, 'include_basic_info': True, 'include_release': True, 'include_platforms': True, 'include_screenshots': True, 'include_trailers': True}})
    total = r['metadata']['total_matching_records']
    for x in r.get('store_items', []):
        if x.get('name') and x.get('visible'): demos[x['appid']] = x
    print('Demos', start, len(demos), 'von', total, flush=True)
    start += 1000; time.sleep(1)
if len(demos) < total * .9: raise SystemExit('Liste unvollstaendig, Verzeichnis bleibt unveraendert')

# 2) Hauptspiele: dort liegen Bilder, Trailer und Beschreibung
ids = sorted({p for x in demos.values() if (p := (x.get('related_items') or {}).get('parent_appid'))})
games = {}
for i in range(0, len(ids), 200):
    r = api('IStoreBrowseService/GetItems', {'ids': [{'appid': g} for g in ids[i:i + 200]],
        'data_request': {'include_assets': True, 'include_basic_info': True, 'include_screenshots': True, 'include_trailers': True}})
    for x in r.get('store_items', []):
        if x.get('success') == 1 and x.get('name'): games[x['appid']] = x
    if i % 5000 == 0: print('Hauptspiele', i, 'von', len(ids), flush=True)
    time.sleep(.3)

# 3) schreiben
index, parts = [], [{} for _ in range(100)]
for i, x in sorted(demos.items()):
    gid = (x.get('related_items') or {}).get('parent_appid') or 0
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
    index.append([i, x['name'], gid, pick(header)])
    parts[i // 10 % 100][i] = {
        'd': datetime.fromtimestamp(rel, ZoneInfo('Europe/Berlin')).strftime('%Y-%m-%d') if rel else '',
        't': [tags[t] for t in tids if t in tags][:5], 'g': [n for t, n in GENRES.items() if t in tids],
        'p': ''.join(c for c, k in (('w', 'windows'), ('m', 'mac'), ('l', 'steamos_linux')) if pf.get(k)),
        'b': pick(info('short_description')) or '', 'v': [d['name'] for d in pick(info('developers')) or []][:3], 's': shots or [], 'm': movie}
os.makedirs(OUT, exist_ok=True)
def write(name, rows, a, b):  # eine Zeile je Demo, damit Git nur Aenderungen speichert
    with open(os.path.join(OUT, name), 'w') as f: f.write(a + '\n' + ',\n'.join(rows) + '\n' + b + '\n')
js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
write('index.json', [js(r) for r in index], '[', ']')
for n, p in enumerate(parts): write(f'{n:02d}.json', [f'"{k}":{js(v)}' for k, v in p.items()], '{', '}')
print('Fertig:', len(index), 'Demos,', len(games), 'Hauptspiele')
