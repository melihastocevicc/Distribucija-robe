# Dodatna analiza rezultata za seminarski rad.
# 1. dio cita gotove rezultate, a 2. dio ponovo pokrece benchmark s drugim parametrima.
import csv
import random
from multiprocessing import Pool
from statistics import mean, stdev

from algoritmi import simulirano_kaljenje, tabu_pretraga
from benchmark import INSTANCE, ucitaj_benchmark
from model import provjeri, ukupni_trosak

# naziv: (algoritam, parametri koji se razlikuju od glavnog poredjenja)
VARIJANTE = {
    "kaljenje, T0=10": (simulirano_kaljenje, {"t_pocetna": 10}),
    "kaljenje, T0=100": (simulirano_kaljenje, {}),
    "kaljenje, T0=1000": (simulirano_kaljenje, {"t_pocetna": 1000}),
    "tabu, 20 promjena": (tabu_pretraga, {"broj_susjeda": 20}),
    "tabu, 100 promjena": (tabu_pretraga, {}),
    "tabu, 400 promjena": (tabu_pretraga, {"broj_susjeda": 400}),
    "kaljenje, 30000 ocjena": (simulirano_kaljenje, {"broj_ocjena": 30000}),
    "tabu, 30000 ocjena": (tabu_pretraga, {"broj_ocjena": 30000}),
}


def permutacijski_test(a, b):
    # Koliko cesto slucajna podjela rezultata da barem ovoliku razliku prosjeka
    slucajno = random.Random(1)
    svi = a + b
    stvarna = abs(mean(a) - mean(b))
    broj = 0
    for i in range(10000):
        slucajno.shuffle(svi)
        if abs(mean(svi[:len(a)]) - mean(svi[len(a):])) >= stvarna - 1e-9:
            broj += 1
    return (broj + 1) / 10001


def pokreni(posao):
    naziv, varijanta = posao
    algoritam, parametri = VARIJANTE[varijanta]
    instanca = ucitaj_benchmark(naziv)
    troskovi = []
    for seed in range(1, 11):
        rjesenje = algoritam(instanca, seed, **parametri)
        if not provjeri(instanca, rjesenje):
            troskovi.append(ukupni_trosak(instanca, rjesenje))
    return 100 * (mean(troskovi) / INSTANCE[naziv][2] - 1)


if __name__ == "__main__":
    print("1. Rasipanje i test razlike")
    rezultati = {}
    for putanja in ["rezultati/vlastite_instance.csv", "rezultati/benchmark.csv"]:
        with open(putanja, encoding="utf-8-sig") as datoteka:
            for red in csv.DictReader(datoteka):
                par = rezultati.setdefault(red["instanca"], {})
                par.setdefault(red["algoritam"], []).append(float(red["trosak"]))
    for naziv, par in rezultati.items():
        a, b = par.values()
        bolji = sum(x < y for x, y in zip(a, b))
        print(naziv, "| st. dev.", round(stdev(a), 2), "/", round(stdev(b), 2),
              "| kaljenje bolje", bolji, "od", len(a),
              "| p =", round(permutacijski_test(a, b), 4))

    print("2. Drugi parametri: koliko je prosjek losiji od objavljenog, u %")
    poslovi = [(naziv, v) for naziv in INSTANCE for v in VARIJANTE]
    with Pool() as pool:
        odgovori = pool.map(pokreni, poslovi, chunksize=1)
    with open("rezultati/parametri.csv", "w", encoding="utf-8-sig", newline="") as izlaz:
        pisac = csv.writer(izlaz)
        pisac.writerow(["instanca", "varijanta", "losije_posto"])
        for (naziv, varijanta), posto in zip(poslovi, odgovori):
            pisac.writerow([naziv, varijanta, round(posto, 1)])
            print(naziv, "|", varijanta, "|", round(posto, 1), "%")
    print("Snimljeno: rezultati/parametri.csv")
