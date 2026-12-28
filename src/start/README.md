# Startseite „Straße von oben“ (seit 28.12.2026)

Die Startseite hat ein eigenes Aussehen. Die Unterseiten nutzen weiter `assets/site.css`.

- `index.html` – Texte und Abschnitte, von Hand gepflegt. Zwischen den Markern (`@head`, `@header`, `@zahlen`, `@umland`, `@leistungswahl`, `@footer`) schreibt `src/build.py`.
- `assets/start/start.css` – Aussehen, von Hand gepflegt.
- `assets/start/start.js` – Menü, Leisten, Schilder mit Finger, Vergleichsbilder, Film, Wagen. Gebaut aus `src/start/js/start.js`, `schilder.js`, `zeig.js`.
- `assets/start/strasse.js` – 3D-Bild (three.js). Gebaut aus `src/start/js/eingang_strasse.js`, `strasse.js`, `relief.js`, `kern.js`. Wird erst nachgeladen, wenn die Seite steht.
- `assets/start/strasse/` – Bilder, Tiefen und Masken der Straße und der sechs Grundstücke. `assets/start/bild/` – übrige Bilder.
- Ohne 3D (altes Gerät, Datensparen) zeigen die Schilder Standbilder und Preise, ohne Skript bleibt die Seite lesbar.

Preise stehen an vier Stellen in `index.html`: Schilder (`.wahl data-preis`), Karten (`.karte`), Abschnitt `#preise`, Fragen. Bei Änderungen alle anpassen.

## Skripte neu bauen
```sh
npm i esbuild@0.28 three@0.188
npx esbuild src/start/js/start.js --bundle --minify --format=iife --target=es2020 --outfile=assets/start/start.js
npx esbuild src/start/js/eingang_strasse.js --bundle --minify --format=iife --target=es2020 --legal-comments=inline --outfile=assets/start/strasse.js
```
Danach `python3 src/build.py`.

## Alte Startseite zurückholen
Letzter Stand davor: Commit `7200af16`. Zurück mit `git revert` des Commits „Neue Startseite …“.
