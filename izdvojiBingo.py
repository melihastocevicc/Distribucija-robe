import csv
import json
from collections import Counter

ULAZ = "podaci/osm_supermarketi.json"
IZLAZ = "podaci/bingo_marketi.csv"

with open(ULAZ, encoding="utf-8") as datoteka:
    podaci = json.load(datoteka)

bingo = []
for market in podaci["elements"]:
    oznake = market["tags"]
    naziv = oznake.get("name", "")
    brend = oznake.get("brand", "")

    # Zadrzavamo samo markete koji u nazivu ili brendu imaju "bingo"
    if "bingo" not in (naziv + " " + brend).lower():
        continue

    # Tacka ima svoje koordinate, a zgrada ima koordinate sredine
    polozaj = market.get("center", market)

    bingo.append({
        "osm_id": market["type"] + "/" + str(market["id"]),
        "naziv": naziv or brend,
        "grad": oznake.get("addr:city", ""),
        "ulica": oznake.get("addr:street", ""),
        "broj": oznake.get("addr:housenumber", ""),
        "lat": polozaj["lat"],
        "lon": polozaj["lon"],
    })

with open(IZLAZ, "w", encoding="utf-8-sig", newline="") as datoteka:
    kolone = ["osm_id", "naziv", "grad", "ulica", "broj", "lat", "lon"]
    pisac = csv.DictWriter(datoteka, fieldnames=kolone)
    pisac.writeheader()
    pisac.writerows(bingo)

print("Ukupno Bingo marketa:", len(bingo))
print("Bez upisanog grada:", sum(1 for m in bingo if m["grad"] == ""))
print("Bez upisane ulice:", sum(1 for m in bingo if m["ulica"] == ""))
print("Nazivi:")
for naziv, broj in Counter(m["naziv"] for m in bingo).most_common():
    print(broj, naziv)