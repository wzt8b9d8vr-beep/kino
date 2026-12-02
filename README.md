# Kino Aurich – Saalbelegung

Zählt die belegten Plätze der Nachmittags- und Abendvorstellungen im Kino Aurich.

- **Nachmittag:** Beginn Mo–Fr 15:30–18:00 Uhr, Sa+So 13:00–18:00 Uhr
- **Abend 1. Runde:** Beginn 18:30–21:00 Uhr (täglich)
- **Abend 2. Runde:** Beginn 21:30–23:30 Uhr (Wochenende)

```
python3 kino_auslastung.py              # heute
python3 kino_auslastung.py 2026-12-05   # bestimmter Tag
```

Ergebnis: `out/auslastung.html` und `out/auslastung.json`.

Daten von kinoheld (betreibt kino-aurich.de): Vorstellungen über
`next-live.kinoheld.de/graphql`, Saalplan über `www.kinoheld.de/ajax/getSeats`
(Status `sf` = frei, sonst belegt). Kino-ID 2127.

## Live-Website

`index.html` ruft die Daten direkt im Browser bei kinoheld ab (beide Schnittstellen erlauben
Aufrufe von fremden Websites) und lädt alle 2 Minuten neu. Sie läuft über GitHub Pages:
Settings → Pages → „Deploy from a branch“ → Branch `claude/jolly-cannon-tfd3ya`, Ordner `/ (root)`.
Adresse: https://wzt8b9d8vr-beep.github.io/kino/
