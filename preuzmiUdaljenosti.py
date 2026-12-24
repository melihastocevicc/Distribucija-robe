import csv
import json
import os
import time

import requests

ULAZ = "podaci/lokacije_velika.csv"
DIJELOVI = "podaci/osrm_dijelovi.json"
SERVER = "https://router.project-osrm.org/table/v1/driving/"
VELICINA = 40  # koliko lokacija ide u jedan dio
PAUZA = 2      # sekundi izmedju dva zahtjeva


def zatrazi(polazista, odredista):
    # OSRM trazi prvo lon pa lat, a tacke se odvajaju sa ;
    tacke = polazista + odredista
    koordinate = ";".join(t["lon"] + "," + t["lat"] for t in tacke)
    n = len(polazista)
    parametri = {
        "annotations": "distance,duration",
        "sources": ";".join(str(i) for i in range(n)),
        "destinations": ";".join(str(i) for i in range(n, len(tacke))),
    }
    odgovor = requests.get(
        SERVER + koordinate,
        params=parametri,
        headers={"User-Agent": "studentski-projekat/1.0"},
        timeout=60,
    )
    odgovor.raise_for_status()
    podaci = odgovor.json()
    return {"metri": podaci["distances"], "sekunde": podaci["durations"]}


with open(ULAZ, encoding="utf-8-sig") as datoteka:
    lokacije = list(csv.DictReader(datoteka))

# Ako smo ranije stali na pola, nastavljamo od snimljenih dijelova
dijelovi = {}
if os.path.exists(DIJELOVI):
    with open(DIJELOVI, encoding="utf-8") as datoteka:
        dijelovi = json.load(datoteka)

poceci = range(0, len(lokacije), VELICINA)
ukupno = len(poceci) ** 2

for red in poceci:
    for kolona in poceci:
        kljuc = str(red) + "-" + str(kolona)
        if kljuc in dijelovi:
            continue

        try:
            dijelovi[kljuc] = zatrazi(
                lokacije[red:red + VELICINA],
                lokacije[kolona:kolona + VELICINA],
            )
        except requests.exceptions.RequestException as greska:
            print("Server nije odgovorio:", greska)
            print("Sacekaj par minuta i pokreni skriptu ponovo, nastavlja odavde.")
            raise SystemExit(1)

        with open(DIJELOVI, "w", encoding="utf-8") as datoteka:
            json.dump(dijelovi, datoteka)
        print("Snimljen dio", len(dijelovi), "od", ukupno)
        time.sleep(PAUZA)

print("Svi dijelovi su preuzeti. Broj lokacija:", len(lokacije))