import csv
import json

DIJELOVI = "podaci/osrm_dijelovi.json"
BROJ_MALA = 26     # centar + 25 marketa
BROJ_VELIKA = 121  # centar + 120 marketa

with open(DIJELOVI, encoding="utf-8") as datoteka:
    dijelovi = json.load(datoteka)

# Pravimo dvije prazne tabele 121 x 121
km = [[None] * BROJ_VELIKA for i in range(BROJ_VELIKA)]
minute = [[None] * BROJ_VELIKA for i in range(BROJ_VELIKA)]

# Svaki dio vracamo na njegovo mjesto u velikoj tabeli
for kljuc, dio in dijelovi.items():
    red, kolona = kljuc.split("-")
    red = int(red)
    kolona = int(kolona)
    for i in range(len(dio["metri"])):
        for j in range(len(dio["metri"][i])):
            metri = dio["metri"][i][j]
            sekunde = dio["sekunde"][i][j]
            if metri is not None and sekunde is not None:
                km[red + i][kolona + j] = round(metri / 1000, 3)
                minute[red + i][kolona + j] = round(sekunde / 60, 2)

prazna = sum(red.count(None) for red in km)
if prazna > 0:
    print("GRESKA: nedostaje", prazna, "udaljenosti. Matrice nisu snimljene.")
    raise SystemExit(1)


def snimi(putanja, matrica, broj):
    with open(putanja, "w", encoding="utf-8", newline="") as datoteka:
        pisac = csv.writer(datoteka)
        for red in matrica[:broj]:
            pisac.writerow(red[:broj])
    print("Snimljeno:", putanja, "- velicina", broj, "x", broj)


snimi("podaci/km_mala.csv", km, BROJ_MALA)
snimi("podaci/minute_mala.csv", minute, BROJ_MALA)
snimi("podaci/km_velika.csv", km, BROJ_VELIKA)
snimi("podaci/minute_velika.csv", minute, BROJ_VELIKA)

print("Od centra do najdaljeg marketa:", max(km[0]), "km,", max(minute[0]), "min")
print("Primjer smjera 1 -> 2:", km[1][2], "km, a 2 -> 1:", km[2][1], "km")