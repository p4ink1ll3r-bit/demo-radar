/* Panel für Zuschauer: zeigt die zuletzt ausgeloste Demo. */
'use strict';
(function () {
  var view = document.getElementById('view');
  var el = DU.el;
  var gist = '';
  var state = null;
  var lastStatus = '';
  var timer = null;

  var POLL = 45000;      // normal alle 45 s
  var POLL_FAST = 15000; // während einer Auslosung
  var POLL_SLOW = 300000; // wenn GitHub bremst

  function spinning() {
    if (!state || !state.spinAt) return false;
    var fresh = Date.now() - state.spinAt < 3 * 60 * 1000;
    return fresh && (!state.now || state.now.at < state.spinAt);
  }

  function timeText(at) {
    if (!at) return '';
    var d = new Date(at);
    var today = new Date().toDateString() === d.toDateString();
    var hm = d.toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
    return today ? 'GEZOGEN UM ' + hm + ' UHR' : 'GEZOGEN AM ' + d.toLocaleDateString('de-DE');
  }

  function message(big, small, coin) {
    var box = el('div', 'msg');
    if (coin) box.appendChild(el('div', 'coin'));
    box.appendChild(el('div', 'big', big));
    if (small) box.appendChild(el('p', null, small));
    return box;
  }

  function render() {
    view.textContent = '';
    

    if (!gist) {
      view.appendChild(message('INSERT COIN', 'Hier erscheint bald die Demo, die im Stream ausgelost wird.', true));
      return;
    }
    if (!state) {
      view.appendChild(message(lastStatus === 'missing' ? 'GAME OVER?' : 'LADE …',
        lastStatus === 'missing' ? 'Die Daten sind gerade nicht erreichbar.' : '', true));
      return;
    }
    if (spinning()) {
      view.appendChild(el('div', 'tag live', '● AUSLOSUNG LÄUFT'));
      var slot = el('div', 'slot');
      slot.appendChild(el('i'));
      slot.appendChild(el('b', null, '???'));
      view.appendChild(slot);
      view.appendChild(el('p', 'spintxt', 'Welche Demo wird heute gespielt? Gleich steht es fest.'));
      return;
    }
    if (!state.now) {
      view.appendChild(message('PRESS START', 'Noch keine Demo ausgelost. Schau beim nächsten DEMOuntag vorbei!', true));
      return;
    }

    var g = state.now;
    view.appendChild(el('div', 'tag', '★ WIRD GESPIELT ★'));
    var card = el('div', 'card');
    var img = el('img');
    img.alt = '';
    img.src = g.img;
    img.addEventListener('error', function () { img.style.visibility = 'hidden'; }, { once: true });
    card.appendChild(img);
    var txt = el('div', 'txt');
    txt.appendChild(el('h2', null, g.name));
    if (g.dev) txt.appendChild(el('p', null, g.dev));
    txt.appendChild(el('div', 'since', timeText(g.at)));
    card.appendChild(txt);
    view.appendChild(card);

    var older = state.last.filter(function (x) { return x.id !== g.id; }).slice(0, 3);
    if (older.length) {
      var hist = el('div', 'hist');
      hist.appendChild(el('h3', null, 'ZULETZT GESPIELT'));
      var ol = el('ol');
      older.forEach(function (x) {
        var li = el('li');
        var im = el('img');
        im.alt = '';
        im.src = x.img;
        li.appendChild(im);
        li.appendChild(el('span', null, x.name));
        ol.appendChild(li);
      });
      hist.appendChild(ol);
      view.appendChild(hist);
    }
  }

  function schedule(ms) {
    clearTimeout(timer);
    timer = setTimeout(load, ms);
  }

  function load() {
    if (!gist) { render(); return; }
    if (document.hidden) { schedule(POLL); return; }
    DU.fetchState(gist).then(function (res) {
      lastStatus = res.status;
      if (res.data) state = res.data;
      render();
      schedule(res.status === 'limit' ? POLL_SLOW : spinning() ? POLL_FAST : POLL);
    });
  }

  document.addEventListener('visibilitychange', function () { if (!document.hidden) load(); });

  function readConfig() {
    var c = window.Twitch.ext.configuration.broadcaster;
    var next = '';
    if (c && c.content) {
      try { next = DU.parseGist(JSON.parse(c.content).gist); } catch (e) { next = ''; }
    }
    if (next !== gist) { gist = next; state = null; DU.resetEtag(); }
    load();
  }

  render();
  window.Twitch.ext.configuration.onChanged(readConfig);
})();
