/* Übersetzt Beschreibungen, die es bei Steam nicht auf Deutsch gibt (katalog/*.json und DETAILS in data.js).
   Läuft nach katalog.py mit dem freien Übersetzer Bergamot (derselbe wie in Firefox), ohne Schlüssel und Kosten.
   data/uebersetzt.json merkt sich alles Übersetzte, damit jede Woche nur Neues dazukommt.
   Vorher: npm i --no-save @browsermt/bergamot-translator@0.4.9 tinyld@1.3.4
   Aufruf: node scripts/uebersetzen.mjs */
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {availableParallelism} from 'node:os';
import {dirname, join} from 'node:path';

const root = join(import.meta.dirname, '..'), at = (...p) => join(root, ...p);
const read = p => fs.readFileSync(p, 'utf8'), hash = t => createHash('md5').update(t).digest('hex').slice(0, 12);
const clean = t => String(t || '').replace(/&(amp|lt|gt|quot|#39|nbsp);/g, (_, e) => ({amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", nbsp: ' '})[e]).replace(/\s+/g, ' ').trim();

/* 1) Texte einsammeln */
const DATA = at('data.js'), CACHE = at('data', 'uebersetzt.json');
const lines = read(DATA).split('\n'), li = lines.findIndex(l => l.startsWith('window.DETAILS='));
const details = JSON.parse(lines[li].slice('window.DETAILS='.length).replace(/;$/, ''));
const parts = Array.from({length: 100}, (_, n) => {const f = at('katalog', String(n).padStart(2, '0') + '.json'); return [f, JSON.parse(read(f))]});
const slots = [...Object.values(details).map(o => [o, 'desc']), ...parts.flatMap(([, p]) => Object.values(p).map(o => [o, 'b']))];
for (const [o, k] of slots) {o[k] = clean(o[k]); delete o.auto}

/* 2) Sprache erkennen: erst häufige Wörter, bei Unklarheit die Bibliothek */
const DE = new Set('der die das und ist ein eine einen du dich dein deine mit von zu im den dem des für auf wird nicht sich als aus bei oder wie über durch werden deiner deinen sie ihre'.split(' '));
const EN = new Set('the and a of to in you your with is for an on from are by or this that game their through into'.split(' '));
const FROM = ['en', 'es', 'fr', 'it', 'pt', 'ru', 'uk', 'cs', 'bg', 'et'];
let detect = () => '';
function lang(t) {
  const w = t.toLowerCase().match(/\p{L}+/gu) || [], d = w.filter(x => DE.has(x)).length, e = w.filter(x => EN.has(x)).length;
  return d >= 2 && d > e ? 'de' : e >= 2 && e > d ? 'en' : detect(t) || (e > d ? 'en' : '');
}

/* 3) Fehlendes übersetzen; klappt das nicht, bleibt das schon Übersetzte trotzdem erhalten */
const old = fs.existsSync(CACHE) ? JSON.parse(read(CACHE)) : {}, cache = {};
const texts = new Set(slots.map(([o, k]) => o[k]).filter(Boolean)), todo = [];
try {
  const only = ['de', 'ja', 'zh', 'ko', ...FROM];
  const tiny = await import('tinyld'); detect = t => tiny.detect(t, {only});
} catch (e) {console.log('Spracherkennung fehlt:', e.message)}
for (const t of texts) {
  const h = hash(t);
  if (h in old) cache[h] = old[h];
  else {const l = lang(t); if (FROM.includes(l)) todo.push([h, t, l]); else if (l === 'de') cache[h] = 0}
}
console.log(texts.size, 'Texte,', todo.length, 'neu zu übersetzen');
const fix = t => t.replace(/\b[Vv]isueller Roman\b/g, 'Visual Novel').replace(/\b[Vv]isuellen Roman\b/g, 'Visual Novel').replace(/\bIch-Perspektive\b/g, 'Ego-Perspektive').replace(/\bPlatformer\b/g, 'Plattformer');
const save = () => fs.writeFileSync(CACHE, '{\n' + Object.keys(cache).sort().map(h => `"${h}":${JSON.stringify(cache[h])}`).join(',\n') + '\n}\n');
if (todo.length) try {
  const main = createRequire(import.meta.url).resolve('@browsermt/bergamot-translator');
  fs.writeFileSync(join(dirname(main), 'worker', 'package.json'), '{"type":"commonjs"}'); // sonst startet der Worker in neuem Node nicht
  const {BatchTranslator, TranslatorBacking} = await import('@browsermt/bergamot-translator');
  const opt = {workers: availableParallelism(), batchSize: 8}, backing = new TranslatorBacking(opt); // behält die Sprachmodelle
  const stop = Date.now() + (+process.env.MINUTEN || 60) * 6e4; let n = 0;
  for (let i = 0; i < todo.length && Date.now() < stop; i += 800) {
    const tr = new BatchTranslator(opt, backing); // regelmäßig neu, sonst läuft der Speicher der Worker voll
    await Promise.all(todo.slice(i, i + 800).map(async ([h, t, from]) => {
      try {cache[h] = fix((await tr.translate({from, to: 'de', text: t, html: false})).target.text.trim()); n++} catch (e) {console.log('ausgelassen', from, e.message)}
    }));
    await tr.delete().catch(() => {});
    save(); if (i % 4000 === 0) console.log(n, 'übersetzt');
  }
  console.log('Fertig:', n, 'von', todo.length);
} catch (e) {console.log('Übersetzer nicht verfügbar:', e.message)}
save();

/* 4) Eintragen */
for (const [o, k] of slots) {const de = o[k] && cache[hash(o[k])]; if (de) {o[k] = de; o.auto = 1}}
lines[li] = 'window.DETAILS=' + JSON.stringify(details) + ';';
fs.writeFileSync(DATA, lines.join('\n'));
for (const [f, p] of parts) fs.writeFileSync(f, '{\n' + Object.entries(p).map(([k, v]) => `"${k}":${JSON.stringify(v)}`).join(',\n') + '\n}\n');
process.exit(0);
