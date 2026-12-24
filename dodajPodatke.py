import csv
from collections import Counter

from pravila import CENTAR_DO, CENTAR_OD, napravi_podatke

SEED = 2026
BROJ_MALA = 25


def ucitaj(putanja):
    with open(putanja, encoding="utf-8-sig") as datoteka:
        return list(csv.reader(datoteka))


def snimi(naziv, marketi):
    with open("instance/" + naziv + "/marketi.csv", "w",
              encoding="utf-8-sig", newline="") as datoteka:
        pisac = csv.DictWriter(datoteka, fieldnames=list(marketi[0].keys()))
        pisac.writeheader()
        pisac.writerows(marketi)

    print("Instanca", naziv, "- marketa:", len(marketi))
    print("  Ukupno paleta:", sum(m["palete"] for m in marketi))
    print("  Velicine:", dict(Counter(m["velicina"] for m in marketi)))
    print("  U gustom naselju:", sum(1 for m in marketi if m["gusto"] == "da"))
    for vozila in ["kombi", "kombi kamion", "kombi kamion tegljac"]:
        izabrani = [m["palete"] for m in marketi if m["vozila"] == vozila]
        print("  Smiju:", vozila, "- marketa:", len(izabrani), "paleta:", sum(izabrani))


with open("instance/velika/lokacije.csv", encoding="utf-8-sig") as datoteka:
    lokacije = list(csv.DictReader(datoteka))
minute = [[float(x) for x in red] for red in ucitaj("instance/velika/minute.csv")]

marketi = napravi_podatke(lokacije, SEED)

# Moze li vozilo stici do svakog marketa i vratiti se na vrijeme?
problemi = 0
for j, market in enumerate(marketi, start=1):
    pocetak = max(CENTAR_OD + minute[0][j], market["od"])
    povratak = pocetak + market["istovar"] + minute[j][0]
    if pocetak > market["do"] or povratak > CENTAR_DO:
        problemi += 1
        print("PROBLEM: do marketa", j, "se ne moze stici na vrijeme")

# Prvih 25 marketa velike instance su isti marketi kao u maloj
snimi("mala", marketi[:BROJ_MALA])
snimi("velika", marketi)
print("Marketi do kojih se ne moze na vrijeme:", problemi)



# Vozila: tip, kapacitet u paletama, fiksni trosak u KM, trosak po km u KM
TIPOVI = [
    ("kombi", 5, 100, 0.47),
    ("kamion", 18, 160, 0.93),
    ("tegljac", 33, 240, 1.43),
]
BROJ_VOZILA = {
    "mala": {"kombi": 8, "kamion": 5, "tegljac": 4},
    "velika": {"kombi": 16, "kamion": 20, "tegljac": 18},
}

for naziv in BROJ_VOZILA:
    with open("instance/" + naziv + "/vozila.csv", "w",
              encoding="utf-8-sig", newline="") as datoteka:
        pisac = csv.writer(datoteka)
        pisac.writerow(["tip", "broj", "kapacitet", "fiksni", "po_km"])
        for tip, kapacitet, fiksni, po_km in TIPOVI:
            pisac.writerow([tip, BROJ_VOZILA[naziv][tip], kapacitet, fiksni, po_km])
    print("Snimljena vozila za instancu", naziv)