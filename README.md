# Demo Radar

Sammelt neue Spiel-Demos auf Steam und zeigt sie auf einer Webseite:

- **Sammlung:** alle Demos der letzten 3 Monate, filterbar nach Genre/Tag, Monat, Tag und Name
- **Swipe:** Karten mit Screenshots und Trailer, Like nach rechts, Dislike nach links (Likes werden im Browser gespeichert)
- **Randomizer:** alle gelikten Games als Titelbilder; der Rahmen springt zufällig durch und bleibt auf einem Game stehen; das gezogene Game wandert automatisch zu „Gespielt“
- **OBS:** `obs.html?gist=…&key=…` als Browserquelle (1920×1080) zeigt Topf und Auslosung live. Likes und Ziehungen liegen in einem privaten GitHub-Gist (Schlüssel nur mit Recht „gist“); die Adresse steht im Reiter Auslosung unter „Im Stream zeigen“.
- **Meine Games:** Listen für Gelikt, Gespielt und Nicht gelikt, Games lassen sich zwischen den Listen verschieben; gespielte Games bekommen 1 bis 5 Sterne (`dr-stars`)
- **Eigene Liste:** Titelsuche über alle Demos auf Steam, Vorschau mit Trailer und Genres, hinzugefügte Games kommen in die Liste und in den Topf; was fehlt, lässt sich selbst eintragen (noch nicht in OBS)

## Aktualisierung

Jeden Montag früh holt GitHub Actions automatisch die neuen Demos (`.github/workflows/update.yml`).
Manuell: Reiter **Actions** → **Demos aktualisieren** → **Run workflow**. Dort lässt sich auch der Swipe-Monat setzen (z. B. `2027-01`).

## Dateien

- `index.html` – die Webseite
- `data.js` – die Demo-Daten (wird vom Update erzeugt)
- `data/details.json` – Zwischenspeicher für Screenshots und Trailer
- `scripts/update.py` – holt die Daten von Steam
- `scripts/katalog.py` – baut `katalog/`, das Verzeichnis aller Steam-Demos für die Eigene Liste, nimmt Demos heraus, die es auf Steam nicht mehr gibt, und merkt sich, welche Englisch und Deutsch können („Entdecken“ zeigt nur Demos mit Englisch) (Steam erlaubt keine direkten Abfragen aus dem Browser)
- `theme/eigene.css` – Aussehen der Eigenen Liste
- `theme/neon.css` – Neon-Design passend zum Logo (wird zuletzt geladen), `theme/icon.svg` – Symbol im Browser-Tab
- `scripts/uebersetzen.mjs` – übersetzt Beschreibungen ohne deutsche Fassung (Zwischenspeicher: `data/uebersetzt.json`)

## Handy und PC verbinden

Unter „Meine Games“ > „Handy und PC verbinden“ einmal den GitHub-Schlüssel (nur Recht „gist“) eintragen und am zweiten Gerät den QR-Code scannen. Beide gleichen sich über denselben privaten Gist ab (`demountag.json`): beim Öffnen, nach jeder Änderung und alle 15 Sekunden. Pro Game gewinnt die neuere Änderung (`dr-t`). `lib/qrcode.js`: qrcode-generator 1.4.4, MIT.
