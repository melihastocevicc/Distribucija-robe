import csv
import os

GRANICA_SATI = 7        # najduza voznja automobilom tamo i nazad
FAKTOR_TERETNA = 1.25   # teretna vozila voze sporije od automobila
BROJ_MALA = 25


def ucitaj_matricu(putanja):
    with open(putanja, encoding="utf-8") as datoteka:
        return [[float(x) for x in red] for red in csv.reader(datoteka)]


def snimi_tabelu(putanja, redovi):
    with open(putanja, "w", encoding="utf-8-sig", newline="") as datoteka:
        csv.writer(datoteka).writerows(redovi)


def snimi_instancu(naziv, izabrani):
    folder = "instance/" + naziv
    os.makedirs(folder, exist_ok=True)

    # Lokacije dobijaju nove redne brojeve: 0, 1, 2...
    kolone = list(lokacije[0].keys())
    redovi = [kolone]
    for novi_rb, i in enumerate(izabrani):
        lokacija = dict(lokacije[i])
        lokacija["rb"] = novi_rb
        redovi.append(list(lokacija.values()))
    snimi_tabelu(folder + "/lokacije.csv", redovi)

    # Iz velikih matrica uzimamo samo redove i kolone izabranih lokacija
    snimi_tabelu(folder + "/km.csv",
                 [[km[i][j] for j in izabrani] for i in izabrani])
    snimi_tabelu(folder + "/minute.csv",
                 [[round(minute[i][j] * FAKTOR_TERETNA, 2) for j in izabrani]
                  for i in izabrani])
    print("Instanca", naziv, "- broj marketa:", len(izabrani) - 1)


with open("podaci/lokacije_velika.csv", encoding="utf-8-sig") as datoteka:
    lokacije = list(csv.DictReader(datoteka))
km = ucitaj_matricu("podaci/km_velika.csv")
minute = ucitaj_matricu("podaci/minute_velika.csv")

# Centar (0) uvijek ostaje, a market samo ako nije predaleko
velika = [0]
for j in range(1, len(lokacije)):
    sati = (minute[0][j] + minute[j][0]) / 60
    if sati <= GRANICA_SATI:
        velika.append(j)

snimi_instancu("mala", list(range(BROJ_MALA + 1)))
snimi_instancu("velika", velika)

najduze = max((minute[0][j] + minute[j][0]) / 60 for j in velika)
print("Najduza voznja teretnim vozilom:", round(najduze * FAKTOR_TERETNA, 2), "h")