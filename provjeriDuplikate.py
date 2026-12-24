import csv
import math

ULAZ = "podaci/bingo_marketi.csv"
GRANICA = 200  # metara


def vazdusna_udaljenost(a, b):
    # Haversine formula: udaljenost dvije tacke na Zemlji, u metrima
    lat1 = math.radians(float(a["lat"]))
    lat2 = math.radians(float(b["lat"]))
    razlika_lat = lat2 - lat1
    razlika_lon = math.radians(float(b["lon"]) - float(a["lon"]))
    h = (math.sin(razlika_lat / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin(razlika_lon / 2) ** 2)
    return 2 * 6371000 * math.asin(math.sqrt(h))


with open(ULAZ, encoding="utf-8-sig") as datoteka:
    marketi = list(csv.DictReader(datoteka))

broj_parova = 0
for i in range(len(marketi)):
    for j in range(i + 1, len(marketi)):
        a = marketi[i]
        b = marketi[j]
        metara = vazdusna_udaljenost(a, b)
        if metara < GRANICA:
            broj_parova += 1
            print("Par", broj_parova, "- udaljenost", round(metara), "m")
            for market in (a, b):
                print("  ", market["naziv"], "| https://www.openstreetmap.org/" + market["osm_id"])

print("Ukupno marketa:", len(marketi))
print("Sumnjivih parova:", broj_parova)