import csv

from pomocne import vazdusna_udaljenost


def ucitaj_matricu(putanja):
    with open(putanja, encoding="utf-8") as datoteka:
        return [[float(x) for x in red] for red in csv.reader(datoteka)]


with open("podaci/lokacije_velika.csv", encoding="utf-8-sig") as datoteka:
    lokacije = list(csv.DictReader(datoteka))
km = ucitaj_matricu("podaci/km_velika.csv")
minute = ucitaj_matricu("podaci/minute_velika.csv")

# Poredimo cestu i vazdusnu liniju za sve parove dalje od 1 km
odnosi = []
brzine = []
krace_od_vazdusne = 0
bez_vremena = 0
for i in range(len(lokacije)):
    for j in range(len(lokacije)):
        vazdusno = vazdusna_udaljenost(lokacije[i], lokacije[j]) / 1000
        if i == j or vazdusno < 1:
            continue
        if minute[i][j] == 0:
            bez_vremena += 1
            continue
        odnosi.append(km[i][j] / vazdusno)
        brzine.append(km[i][j] / (minute[i][j] / 60))
        if km[i][j] < vazdusno:
            krace_od_vazdusne += 1

print("Provjereno parova:", len(odnosi))
print("Cesta krace od vazdusne linije:", krace_od_vazdusne)
print("Vrijeme voznje jednako 0:", bez_vremena)
print("Odnos cesta/vazdusno: prosjek", round(sum(odnosi) / len(odnosi), 2),
      "najmanji", round(min(odnosi), 2), "najveci", round(max(odnosi), 2))
print("Brzina u km/h: prosjek", round(sum(brzine) / len(brzine), 1),
      "najmanja", round(min(brzine), 1), "najveca", round(max(brzine), 1))

# Nekoliko ruta za rucnu provjeru na Google Maps
print("Rucna provjera, od centra do marketa:")
for j in [1, 25, 60, 90, 120]:
    print("Market", j, "- OSRM:", km[0][j], "km,", minute[0][j], "min")
    print("  https://www.google.com/maps/dir/"
          + lokacije[0]["lat"] + "," + lokacije[0]["lon"] + "/"
          + lokacije[j]["lat"] + "," + lokacije[j]["lon"])