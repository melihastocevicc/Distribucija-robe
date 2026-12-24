import csv

from pomocne import vazdusna_udaljenost

ULAZ = "podaci/bingo_ocisceni.csv"
BROJ_MALA = 25

centar = {
    "osm_id": "",
    "naziv": "Distributivni centar Bingo",
    "grad": "Tuzla",
    "ulica": "Bosanska Poljana",
    "broj": "bb",
    "lat": 44.514447,
    "lon": 18.584353,
}


def snimi(putanja, marketi):
    # Centar je uvijek prvi i ima redni broj 0
    lokacije = [centar] + marketi
    with open(putanja, "w", encoding="utf-8-sig", newline="") as datoteka:
        pisac = csv.writer(datoteka)
        pisac.writerow(["rb"] + list(centar.keys()))
        for rb, lokacija in enumerate(lokacije):
            pisac.writerow([rb] + list(lokacija.values()))
    print("Snimljeno:", putanja, "- broj marketa:", len(marketi))


with open(ULAZ, encoding="utf-8-sig") as datoteka:
    marketi = list(csv.DictReader(datoteka))

# Redamo markete od najblizeg do najdaljeg od centra
marketi.sort(key=lambda market: vazdusna_udaljenost(centar, market))

snimi("podaci/lokacije_mala.csv", marketi[:BROJ_MALA])
snimi("podaci/lokacije_velika.csv", marketi)

najdalji_mala = vazdusna_udaljenost(centar, marketi[BROJ_MALA - 1]) / 1000
najdalji_velika = vazdusna_udaljenost(centar, marketi[-1]) / 1000
print("Mala instanca, najdalji market:", round(najdalji_mala, 1), "km vazdusno")
print("Velika instanca, najdalji market:", round(najdalji_velika, 1), "km vazdusno")