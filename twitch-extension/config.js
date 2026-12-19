/* Konfiguration für den Streamer: Gist-ID speichern. */
'use strict';
(function () {
  var input = document.getElementById('gist');
  var save = document.getElementById('save');
  var stateEl = document.getElementById('state');
  var authorized = false;

  function show(text, kind) {
    stateEl.textContent = text;
    stateEl.className = 'state' + (kind ? ' ' + kind : '');
  }

  function check() {
    var raw = input.value;
    var id = DU.parseGist(raw);
    save.disabled = !id || !authorized;
    if (DU.looksLikeToken(raw)) show(id ? 'Der Schlüssel aus der Adresse wird ignoriert, gespeichert wird nur die Gist-ID.' : 'Das sieht nach einem Schlüssel aus. Bitte nur die Gist-ID eintragen.', id ? '' : 'err');
    else if (raw.trim() && !id) show('Das ist keine gültige Gist-ID.', 'err');
    else show('');
  }

  input.addEventListener('input', check);

  save.addEventListener('click', function () {
    var id = DU.parseGist(input.value);
    if (!id) return;
    save.disabled = true;
    show('Prüfe den Gist …');
    DU.resetEtag();
    DU.fetchState(id).then(function (res) {
      if (res.status === 'missing') { show('Diesen Gist gibt es nicht. Stimmt die ID?', 'err'); save.disabled = false; return; }
      window.Twitch.ext.configuration.set('broadcaster', '1', JSON.stringify({ gist: id }));
      input.value = id;
      var now = res.data && res.data.now;
      if (res.status === 'ok' && now) show('Gespeichert. Gerade gespielt: ' + now.name, 'ok');
      else if (res.status === 'ok' || res.status === 'empty') show('Gespeichert. Nach der nächsten Auslosung erscheint die Demo im Panel.', 'ok');
      else show('Gespeichert. GitHub hat gerade nicht geantwortet, das Panel versucht es später wieder.', 'ok');
      save.disabled = false;
    });
  });

  window.Twitch.ext.onAuthorized(function () { authorized = true; check(); });
  window.Twitch.ext.configuration.onChanged(function () {
    var c = window.Twitch.ext.configuration.broadcaster;
    if (c && c.content && !input.value) {
      try { input.value = JSON.parse(c.content).gist || ''; } catch (e) { /* leer lassen */ }
      check();
    }
  });
})();
