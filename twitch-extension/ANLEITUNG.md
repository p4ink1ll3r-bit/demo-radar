# DEMOuntag-Panel für Twitch einreichen

Das Panel zeigt unter deinem Stream, welche Demo gerade gespielt wird (Titelbild, Name, Entwickler, Uhrzeit der Auslosung), darunter die letzten drei gespielten Demos. Während der Auslosung steht dort „Auslosung läuft“. Die Daten kommen aus der Datei `jetzt.json` in deinem Gist. Das Panel liest sie **ohne** deinen GitHub-Schlüssel, nur mit der Gist-ID.

## Was du brauchst

- `demountag-twitch-extension.zip` (die Dateien, die du hochlädst)
- Die Bilder im Ordner `store-bilder/`
- Zwei-Faktor-Anmeldung auf Twitch muss an sein (sonst lässt dich die Developer Console keine Extension anlegen)

## 1. Extension anlegen

1. https://dev.twitch.tv/console/extensions öffnen und mit deinem Twitch-Konto anmelden.
2. **Create Extension**. Name z. B. `DEMOuntag` (muss auf Twitch einmalig sein, sonst `DEMOuntag Panel`).
3. Typ: nur **Panel** anhaken. Kein Video-Overlay, keine Komponente, kein Mobile.

## 2. Einstellungen in der Version 0.0.1

**Asset Hosting**
- Panel Viewer Path: `panel.html`
- Panel Height: `500`
- Config Path: `config.html`
- Live Config Path: leer lassen

**Capabilities**
- Configuration Service: **Extension Configuration Service** (Twitch speichert die Gist-ID, du brauchst keinen eigenen Server).
- Required Configurations: leer lassen.
- Bits, Chat, Identity Link, Subscription Status: alles aus.
- Allowlist for URL Fetching Domains: `https://api.github.com`
- Allowlist for Image Domains: `https://shared.akamai.steamstatic.com` und `https://cdn.akamai.steamstatic.com`
- Allowlist for Media Domains: leer
- Allowlist for Panel/Config URLs (Links): leer

## 3. Selbst testen (Hosted Test)

1. Im Reiter **Files** die ZIP-Datei hochladen.
2. Status auf **Hosted Test** stellen. Unter „Access“ deinen eigenen Kanal als Tester eintragen.
3. Auf Twitch: Creator Dashboard › Erweiterungen › „Meine Erweiterungen“ › DEMOuntag installieren, Zahnrad öffnen.
4. Auf der DEMOuntag-Seite unter **Auslosung › Im Stream zeigen** die **Gist-ID** kopieren und in der Konfiguration einfügen, **Speichern**.
5. Als Panel aktivieren. Eine Auslosung machen, nach spätestens einer Minute zeigt das Panel die Demo.

Wichtig: Im Hosted Test sehen nur du und eingetragene Tester das Panel. Deine Zuschauer sehen es erst nach der Freigabe.

## 4. Store-Seite ausfüllen (Reiter „Extension Settings / Discoverability“)

- Icon 100×100: `store-bilder/icon-100x100.png`
- Suchsymbol 24×24: `store-bilder/icon-24x24.png`
- Discovery-Bild 300×200: `store-bilder/discovery-300x200.png`
- Screenshots: `store-bilder/screenshot-panel.png`, `screenshot-auslosung.png`, `screenshot-config.png`. Besser noch: einen echten Screenshot von deinem Kanal mit einer echten Demo nachreichen, die Bilder hier haben Platzhalter-Grafiken.
- Kurzbeschreibung (Summary) und Beschreibung: Texte unten, auf Englisch, weil das Review-Team Englisch liest.

## 5. Zur Prüfung einreichen

Status auf **Ready for Review** stellen und die Felder mit den Texten unten füllen. Die Prüfung dauert meist ein paar Tage, manchmal bis zu zwei Wochen. Wenn etwas fehlt, schreibt Twitch per Mail, was zu ändern ist. Dann neue Version (0.0.2) anlegen, ZIP neu hochladen, wieder einreichen.

Nach der Freigabe: **Release** drücken, dann bei dir im Dashboard aktivieren. Fertig.

---

## Texte zum Einfügen

**Summary**
> Shows viewers which Steam game demo the streamer is playing right now, picked live in the DEMOuntag random draw.

**Description**
> DEMOuntag is a stream format where the streamer collects new Steam game demos and draws one at random live on stream. This panel shows the demo that was drawn (header image, title, developer, time of the draw) and the last three demos played. While a draw is running, the panel shows a "draw in progress" animation.
> The data comes from a small JSON file (jetzt.json) in a GitHub Gist that the streamer's DEMOuntag website updates. The panel only reads it, without any login or token. No chat, no Bits, no user data, no external links.

**Testing instructions / Walkthrough**
> No test account, backend or game setup is needed. Code language: plain HTML, CSS and JavaScript (not minified). The only fetched URL is https://api.github.com/gists/{id}; images come from shared.akamai.steamstatic.com.
> 1. Install the extension and open the configuration page.
> 2. Enter this Gist ID: GIST-ID-HIER-EINTRAGEN and click "SPEICHERN" (German for "save"). The page confirms with the title of the current demo.
> 3. Activate the extension as a panel. The panel shows the current demo, its developer, the time of the draw and the last demos played.
> 4. Without a configured Gist ID, the panel shows an idle screen ("INSERT COIN").
> The UI is in German because the channel streams in German.

**Changelog**
> 0.0.1: First version. Panel showing the currently played demo and the last three demos; config page to set the Gist ID.

Vor dem Einreichen in den Testanweisungen `GIST-ID-HIER-EINTRAGEN` durch deine Gist-ID ersetzen und vorher einmal auslosen, damit die Prüfer etwas sehen.
