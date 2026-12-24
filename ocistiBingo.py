import csv

from pomocne import vazdusna_udaljenost

ULAZ = "podaci/bingo_marketi.csv"
IZLAZ = "podaci/bingo_ocisceni.csv"
GRANICA = 200  # metara

with open(ULAZ, encoding="utf-8-sig") as datoteka:
    marketi = list(csv.DictReader(datoteka))

# Marketi s upisanom ulicom idu prvi, pa njih radije zadrzavamo
marketi.sort(key=lambda market: market["ulica"] == "")

zadrzani = []
for market in marketi:
    preblizu = False
    for drugi in zadrzani:
        if vazdusna_udaljenost(market, drugi) < GRANICA:
            preblizu = True
            print("Izostavljen", market["osm_id"], "- blizu je", drugi["osm_id"])
            break
    if not preblizu:
        zadrzani.append(market)

with open(IZLAZ, "w", encoding="utf-8-sig", newline="") as datoteka:
    pisac = csv.DictWriter(datoteka, fieldnames=list(zadrzani[0].keys()))
    pisac.writeheader()
    pisac.writerows(zadrzani)

print("Prije ciscenja:", len(marketi))
print("Poslije ciscenja:", len(zadrzani))