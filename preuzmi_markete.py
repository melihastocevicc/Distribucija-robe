import json
import os
import time
from collections import Counter

import requests

# Glavni server i rezervni server (oba koriste OpenStreetMap podatke)
SERVERI = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]

# Trazimo sve supermarkete unutar granica BiH
UPIT = """
[out:json][timeout:120];
area["ISO3166-1"="BA"]["admin_level"="2"]->.bih;
nwr["shop"="supermarket"](area.bih);
out center;
"""


def preuzmi():
    # Tri kruga pokusaja, u svakom probamo oba servera
    for krug in range(1, 4):
        for server in SERVERI:
            print("Krug", krug, "- pokusavam:", server)
            try:
                odgovor = requests.post(
                    server,
                    data={"data": UPIT},
                    headers={"User-Agent": "studentski-projekat/1.0"},
                    timeout=180,
                )
                odgovor.raise_for_status()
                podaci = odgovor.json()
            except requests.exceptions.RequestException as greska:
                print("  Nije uspjelo:", greska)
                continue

            if "remark" in podaci or not podaci.get("elements"):
                print("  Podaci su prazni ili nepotpuni.")
                continue

            print("  Uspjelo!")
            return podaci

        if krug < 3:
            print("Cekam 30 sekundi...")
            time.sleep(30)

    return None


podaci = preuzmi()
if podaci is None:
    print("Nijedan server nije odgovorio. Pokusaj ponovo kasnije.")
    raise SystemExit(1)

os.makedirs("podaci", exist_ok=True)
with open("podaci/osm_supermarketi.json", "w", encoding="utf-8") as datoteka:
    json.dump(podaci, datoteka, ensure_ascii=False, indent=1)

# Brojimo koliko marketa ima svaki lanac
brojac = Counter()
for market in podaci["elements"]:
    oznake = market["tags"]
    naziv = oznake.get("brand") or oznake.get("name") or "bez naziva"
    brojac[naziv] += 1

print("Stanje podataka:", podaci["osm3s"]["timestamp_osm_base"])
print("Ukupno supermarketa:", len(podaci["elements"]))
for naziv, broj in brojac.most_common(20):
    print(broj, naziv)