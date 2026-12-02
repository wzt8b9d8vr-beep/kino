# Kino Aurich – Saalbelegung

Zählt die belegten Plätze der Abendvorstellungen im Kino Aurich.

- **1. Runde:** Beginn 18:30–21:00 Uhr (täglich)
- **2. Runde:** Beginn 21:30–23:30 Uhr (Wochenende)

```
python3 kino_auslastung.py              # heute
python3 kino_auslastung.py 2026-12-05   # bestimmter Tag
```

Ergebnis: `out/auslastung.html` und `out/auslastung.json`.

Daten von kinoheld (betreibt kino-aurich.de): Vorstellungen über
`next-live.kinoheld.de/graphql`, Saalplan über `www.kinoheld.de/ajax/getSeats`
(Status `sf` = frei, sonst belegt). Kino-ID 2127.
