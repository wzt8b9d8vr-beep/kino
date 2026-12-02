#!/usr/bin/env python3
"""Belegte Plätze im Kino Aurich pro Vorstellungsrunde zählen.

Quelle: kinoheld (betreibt kino-aurich.de).
  - Vorstellungen:  GraphQL  https://next-live.kinoheld.de/graphql  (shows)
  - Saalplan:       POST     https://www.kinoheld.de/ajax/getSeats
    Sitzstatus "sf" = frei, alles andere (v. a. "ss") = belegt
    (das ist das orange Feld mit dem weißen Männchen).

Aufruf:
  python3 kino_auslastung.py                 # heute
  python3 kino_auslastung.py 2026-12-05      # bestimmter Tag
Schreibt out/auslastung.json und out/auslastung.html.
"""
import json
import sys
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

CINEMA_ID = "2127"  # Kino Aurich bei kinoheld
TZ = ZoneInfo("Europe/Berlin")
GRAPHQL = "https://next-live.kinoheld.de/graphql"
SEATS = "https://www.kinoheld.de/ajax/getSeats"
HERE = Path(__file__).resolve().parent

def runden_fuer(datum):
    """Vorstellungsrunden eines Tages: (Name, frühester Beginn, spätester Beginn, nur Wochenende?)."""
    sa_so = datum.weekday() >= 5
    return [
        ("Nachmittag", time(13, 0) if sa_so else time(15, 30), time(18, 0), False),
        ("Abend · 1. Runde", time(18, 30), time(21, 0), False),
        ("Abend · 2. Runde", time(21, 30), time(23, 30), True),
    ]


WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


def post(url, data, headers):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "kino-auslastung", **headers})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def shows_am(tag):
    q = """query($c: ID, $d: [Date!]) { shows(cinemaId: $c, dates: $d) { data {
        name beginning urlSlug auditorium { name } } } }"""
    body = json.dumps({"query": q, "variables": {"c": CINEMA_ID, "d": [tag]}}).encode()
    res = post(GRAPHQL, body, {"Content-Type": "application/json", "Accept-Language": "de"})
    return res["data"]["shows"]["data"]


def sitze(show_slug):
    body = urllib.parse.urlencode({"cid": CINEMA_ID, "showId": show_slug, "mode": "widget"}).encode()
    res = post(SEATS, body, {"Content-Type": "application/x-www-form-urlencoded"})
    status = Counter(s["status"] for s in res["seats"].values())
    gesamt = sum(status.values())
    frei = status.get("sf", 0)
    return gesamt - frei, gesamt


def auswerten(tag):
    datum = datetime.strptime(tag, "%Y-%m-%d").date()
    wochenende = datum.weekday() >= 4  # Fr, Sa, So
    runden = []
    alle = shows_am(tag)
    for name, von, bis, nur_we in runden_fuer(datum):
        vorst = []
        for s in alle:
            beginn = datetime.fromisoformat(s["beginning"]).astimezone(TZ)
            if beginn.date() != datum or not (von <= beginn.time() <= bis):
                continue
            belegt, plaetze = sitze(s["urlSlug"])
            vorst.append({
                "zeit": beginn.strftime("%H:%M"),
                "film": s["name"],
                "saal": (s.get("auditorium") or {}).get("name") or "",
                "belegt": belegt,
                "plaetze": plaetze,
            })
        if nur_we and not wochenende and not vorst:
            continue
        vorst.sort(key=lambda v: (v["zeit"], v["saal"]))
        runden.append({
            "name": name,
            "fenster": f"{von:%H:%M}–{bis:%H:%M} Uhr",
            "belegt": sum(v["belegt"] for v in vorst),
            "plaetze": sum(v["plaetze"] for v in vorst),
            "vorstellungen": vorst,
        })
    return {
        "datum": tag,
        "datum_text": f"{WOCHENTAGE[datum.weekday()]}, {datum:%d.%m.%Y}",
        "stand": datetime.now(TZ).strftime("%d.%m.%Y, %H:%M Uhr"),
        "runden": runden,
    }


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else datetime.now(TZ).strftime("%Y-%m-%d")
    daten = auswerten(tag)
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    (out / "auslastung.json").write_text(json.dumps(daten, ensure_ascii=False, indent=1))
    vorlage = (HERE / "vorlage.html").read_text()
    js = json.dumps(daten, ensure_ascii=False).replace("<", "\\u003c")
    (out / "auslastung.html").write_text(vorlage.replace("/*DATEN*/null", js))
    for r in daten["runden"]:
        print(f"{r['name']}: {r['belegt']} Gäste ({len(r['vorstellungen'])} Vorstellungen)")
        for v in r["vorstellungen"]:
            print(f"   {v['zeit']}  {v['saal']:7} {v['belegt']:4}/{v['plaetze']:<4} {v['film']}")


if __name__ == "__main__":
    main()
