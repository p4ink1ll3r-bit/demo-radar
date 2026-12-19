/* Gemeinsame Teile für Panel und Konfiguration.
   Datenquelle: die Datei jetzt.json im Gist, den die DEMOuntag-Seite anlegt.
   Gelesen wird ohne Schlüssel über die öffentliche GitHub-API. */
'use strict';
var DU = (function () {
  var IMG_HOSTS = ['shared.akamai.steamstatic.com', 'cdn.akamai.steamstatic.com'];

  // Nimmt eine Gist-ID oder die OBS-Adresse (…?gist=ID&key=…) und gibt nur die ID zurück.
  function parseGist(input) {
    var s = String(input || '').trim();
    var m = s.match(/[?&]gist=([0-9a-f]+)/i) || s.match(/gist\.github\.com\/(?:[^/]+\/)?([0-9a-f]+)/i) || s.match(/^([0-9a-f]+)$/i);
    var id = m ? m[1] : '';
    return /^[0-9a-f]{20,40}$/i.test(id) ? id.toLowerCase() : '';
  }

  function looksLikeToken(input) {
    return /ghp_|github_pat_|gho_|[?&]key=/i.test(String(input || ''));
  }

  function steamId(v) {
    var s = String(v == null ? '' : v);
    return /^\d{1,10}$/.test(s) ? s : '';
  }

  // Nur Steam-Bilder zulassen, sonst das Standardbild aus der App-ID bauen.
  function safeImg(url, id) {
    try {
      var u = new URL(url);
      if (u.protocol === 'https:' && IMG_HOSTS.indexOf(u.hostname) >= 0) return u.href;
    } catch (e) { /* ungültige Adresse */ }
    return id ? 'https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/' + id + '/header.jpg' : '';
  }

  function cleanGame(g) {
    if (!g || typeof g !== 'object') return null;
    var id = steamId(g.id);
    var name = String(g.name || '').slice(0, 120);
    if (!id || !name) return null;
    return { id: id, name: name, img: safeImg(g.img, id), dev: String(g.dev || '').slice(0, 120), at: +g.at || 0 };
  }

  function cleanState(raw) {
    var o = raw && typeof raw === 'object' ? raw : {};
    var last = Array.isArray(o.last) ? o.last.map(cleanGame).filter(Boolean).slice(0, 5) : [];
    return { now: cleanGame(o.now), last: last, spinAt: +o.spinAt || 0 };
  }

  // Holt jetzt.json. Mit ETag, damit unveränderte Abfragen GitHub nichts kosten.
  // Ergebnis: {status:'ok'|'same'|'empty'|'missing'|'limit'|'error', data}
  var etag = '';
  function fetchState(gist) {
    var headers = { 'Accept': 'application/vnd.github+json' };
    if (etag) headers['If-None-Match'] = etag;
    return fetch('https://api.github.com/gists/' + encodeURIComponent(gist), { headers: headers, cache: 'no-store' })
      .then(function (r) {
        if (r.status === 304) return { status: 'same' };
        if (r.status === 404) return { status: 'missing' };
        if (r.status === 403 || r.status === 429) return { status: 'limit' };
        if (!r.ok) return { status: 'error' };
        etag = r.headers.get('ETag') || '';
        return r.json().then(function (g) {
          var f = g && g.files && g.files['jetzt.json'];
          if (!f || typeof f.content !== 'string') return { status: 'empty', data: cleanState(null) };
          var parsed = null;
          try { parsed = JSON.parse(f.content); } catch (e) { parsed = null; }
          return { status: 'ok', data: cleanState(parsed) };
        });
      })
      .catch(function () { return { status: 'error' }; });
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function resetEtag() { etag = ''; }

  return { parseGist: parseGist, looksLikeToken: looksLikeToken, fetchState: fetchState, el: el, resetEtag: resetEtag };
})();
