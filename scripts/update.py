"""Holt alle Steam-Demos der letzten N Tage, Details fuer den Swipe-Monat und baut data.js.
Aufruf: python scripts/update.py [--days 92] [--swipe-month 2026-12]"""
import json, re, sys, time, html, os, subprocess, argparse
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--days', type=int, default=92)
ap.add_argument('--swipe-month', default=os.environ.get('SWIPE_MONTH') or '2026-12')
a = ap.parse_args()
now = datetime.now(ZoneInfo('Europe/Berlin'))
since = (now - timedelta(days=a.days)).replace(tzinfo=None, hour=0, minute=0, second=0, microsecond=0)

def get(url, tries=5):
    for i in range(tries):
        p = subprocess.run(['curl', '-s', '--compressed', '-m', '40', '-w', '\n%{http_code}', url], capture_output=True)
        body, _, code = p.stdout.decode('utf-8', 'replace').rpartition('\n')
        if code == '200' and body.strip() not in ('', 'null'):
            try: return json.loads(body)
            except Exception: pass
        time.sleep(60 if code == '429' else 5)
    return None

# 1) Tags
tags = {x['tagid']: x['name'] for x in (get('https://store.steampowered.com/tagdata/populartags/german') or [])}

# 2) Demo-Liste
rows, start, stop = [], 0, False
while not stop:
    d = get(f'https://store.steampowered.com/search/results/?query&start={start}&count=100&category1=10&sort_by=Released_DESC&infinite=1&cc=de&l=english')
    if not d: raise SystemExit('Steam-Suche nicht erreichbar')
    items = re.split(r'<a href="', d['results_html'])[1:]
    if not items: break
    for r in items:
        href = r.split('"')[0]
        appid = re.search(r'data-ds-appid="(\d+)"', r).group(1)
        title = html.unescape(re.search(r'<span class="title">(.*?)</span>', r, re.S).group(1)).strip()
        rel = re.search(r'search_released[^>]*>(.*?)</div>', r, re.S).group(1).strip()
        try: dt = datetime.strptime(rel, '%d %b, %Y')
        except Exception: continue
        if dt < since: stop = True; continue
        m = re.search(r'/app/(\d+)/', href); g = m.group(1) if m else appid
        t = re.search(r'data-ds-tagids="\[([\d,]*)\]"', r)
        tids = [int(x) for x in t.group(1).split(',') if x] if t else []
        p = ''.join(c for c, k in (('w', 'win'), ('m', 'mac'), ('l', 'linux')) if f'platform_img {k}' in r)
        im = re.search(r'/apps/\d+/([0-9a-f]{40})/capsule_231x87', r)
        rows.append([appid, title, dt.strftime('%Y-%m-%d'), '' if g == appid else g, [tags[i] for i in tids if i in tags][:5], p, im.group(1) if im else ''])
    print('Liste', start, len(rows), rel, flush=True)
    start += 100; time.sleep(1)

# 3) Details (Screenshots, Trailer) fuer den Swipe-Monat, mit Cache
cache_p = os.path.join(ROOT, 'data', 'details.json')
cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
need = []
for r in rows:
    g = r[3] or r[0]
    if r[2].startswith(a.swipe_month) and g not in cache and g not in need: need.append(g)
def det(g):
    d = get(f'https://store.steampowered.com/api/appdetails?appids={g}&l=german&cc=de')
    x = ((d or {}).get(g) or {}).get('data') or {}
    return g, dict(name=x.get('name'), desc=x.get('short_description'), header=x.get('header_image'),
        genres=[y['description'] for y in x.get('genres', [])], dev=x.get('developers', []),
        shots=[s['path_thumbnail'] for s in x.get('screenshots', [])[:6]],
        movie=[dict(thumb=m.get('thumbnail'), hls=m.get('hls_h264'), mp4=(m.get('mp4') or {}).get('480')) for m in x.get('movies', [])[:1]]) if d else None
with ThreadPoolExecutor(4) as ex:
    for i, (g, v) in enumerate(ex.map(det, need)):
        if v: cache[g] = v
        if i % 100 == 0: print('Details', i, len(need), flush=True)
os.makedirs(os.path.dirname(cache_p), exist_ok=True)
json.dump(cache, open(cache_p, 'w'), ensure_ascii=False)

# 4) data.js
gids = {r[3] or r[0] for r in rows if r[2].startswith(a.swipe_month)}
det_out = {k: v for k, v in cache.items() if k in gids and v.get('name')}
with open(os.path.join(ROOT, 'data.js'), 'w') as f:
    f.write('window.DEMOS=[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n];\n')
    f.write('window.DETAILS=' + json.dumps(det_out, ensure_ascii=False) + ';\n')
    f.write('window.SWIPE_MONTH=' + json.dumps(a.swipe_month) + ';\n')
    f.write('window.STAND=' + json.dumps(now.strftime('%d.%m.%Y, %H:%M Uhr')) + ';\n')
print('Fertig:', len(rows), 'Demos,', len(det_out), 'mit Details')
