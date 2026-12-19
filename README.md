# Demo Radar

Sammelt neue Spiel-Demos auf Steam und zeigt sie auf einer Webseite:

- **Sammlung:** alle Demos der letzten 3 Monate, filterbar nach Genre/Tag, Monat, Tag und Name
- **Swipe:** Karten mit Screenshots und Trailer, Like nach rechts, Dislike nach links (Likes werden im Browser gespeichert)
- **Randomizer:** alle gelikten Games als Titelbilder; der Rahmen springt zufällig durch und bleibt auf einem Game stehen; das gezogene Game wandert automatisch zu „Gespielt“
- **OBS:** `obs.html?gist=…&key=…` als Browserquelle (1920×1080) zeigt Topf und Auslosung live. Likes und Ziehungen liegen in einem privaten GitHub-Gist (Schlüssel nur mit Recht „gist“); die Adresse steht im Reiter Auslosung unter „Im Stream zeigen“.
- **Meine Games:** Listen für Gelikt, Gespielt und Nicht gelikt, Games lassen sich zwischen den Listen verschieben

## Aktualisierung

Jeden Montag früh holt GitHub Actions automatisch die neuen Demos (`.github/workflows/update.yml`).
Manuell: Reiter **Actions** → **Demos aktualisieren** → **Run workflow**. Dort lässt sich auch der Swipe-Monat setzen (z. B. `2027-01`).

## Dateien

- `index.html` – die Webseite
- `data.js` – die Demo-Daten (wird vom Update erzeugt)
- `data/details.json` – Zwischenspeicher für Screenshots und Trailer
- `scripts/update.py` – holt die Daten von Steam
