import csv
import math
import os

import requests

from algoritmi import ALGORITMI
from model import provjeri, ukupni_trosak

IZVOR = ("https://raw.githubusercontent.com/TymurMirzaiev/hfvrptw-heuristics/"
         "552a0a994b76e6aa537aaeb1a96c65fb5037740d/data/solomon/")
BROJ_POKRETANJA = 10
BROJ_OCJENA = 100000

# Liu i Shen, struktura troskova A: (kapacitet, fiksni trosak)
FLOTE = {
    "C1": [(100, 300), (200, 800), (300, 1350)],
    "R1": [(30, 50), (50, 80), (80, 140), (120, 250), (200, 500)],
    "RC2": [(100, 150), (200, 350), (300, 550), (400, 800), (500, 1100), (1000, 2500)],
}

# naziv: (datoteka, flota ili None, najbolje objavljeno rjesenje)
INSTANCE = {
    "C101": ("C101", None, 827.3),
    "C208": ("C208", None, 585.8),
    "R101": ("R101", None, 1637.7),
    "R208": ("R208", None, 701.0),
    "RC108": ("RC108", None, 1114.2),
    "C101A": ("C101", "C1", 7226.51),
    "R101A": ("R101", "R1", 4536.40),
    "RC208A": ("RC208", "RC2", 4075.04),
}


def preuzmi():
    # Preuzima samo datoteke koje jos nemamo
    os.makedirs("benchmark", exist_ok=True)
    for datoteka in sorted({opis[0] for opis in INSTANCE.values()}):
        for nastavak in [".vrp", ".sol"]:
            putanja = "benchmark/" + datoteka + nastavak
            if not os.path.exists(putanja):
                odgovor = requests.get(IZVOR + datoteka + nastavak, timeout=60)
                odgovor.raise_for_status()
                with open(putanja, "w", encoding="utf-8") as izlaz:
                    izlaz.write(odgovor.text)
                print("Preuzeto:", putanja)


def procitaj_vrp(datoteka):
    zaglavlje = {}
    dijelovi = {}
    dio = None
    with open("benchmark/" + datoteka + ".vrp", encoding="utf-8") as ulaz:
        for red in ulaz:
            red = red.strip()
            if red.endswith("_SECTION"):
                dio = red
                dijelovi[dio] = []
            elif ":" in red:
                kljuc, vrijednost = red.split(":")
                zaglavlje[kljuc.strip()] = vrijednost.strip()
            elif dio and red and red != "EOF":
                dijelovi[dio].append([float(x) for x in red.split()])
    return zaglavlje, dijelovi


def ucitaj_benchmark(naziv):
    datoteka, flota, najbolje = INSTANCE[naziv]
    zaglavlje, dijelovi = procitaj_vrp(datoteka)
    tacke = [(red[1], red[2]) for red in dijelovi["NODE_COORD_SECTION"]]
    n = len(tacke)

    udaljenost = [[math.dist(a, b) for b in tacke] for a in tacke]
    if flota is None:
        # Pravilo iz izvora: odsijecanje na jednu decimalu
        udaljenost = [[math.floor(10 * x) / 10 for x in red] for red in udaljenost]
        vozila = {"vozilo": {"broj": int(zaglavlje["VEHICLES"]),
                             "kapacitet": float(zaglavlje["CAPACITY"]),
                             "fiksni": 0, "po_km": 1}}
    else:
        # Broj vozila je neogranicen, 100 je dovoljno za 100 kupaca
        vozila = {}
        for slovo, (kapacitet, fiksni) in zip("ABCDEF", FLOTE[flota]):
            vozila[slovo] = {"broj": 100, "kapacitet": kapacitet,
                             "fiksni": fiksni, "po_km": 1}

    return {
        "naziv": naziv,
        "tacke": tacke,
        "km": udaljenost,
        "minute": udaljenost,
        "vozila": vozila,
        "cilj": "udaljenost" if flota is None else "vrijeme",
        "palete": [int(red[1]) for red in dijelovi["DEMAND_SECTION"]],
        "od": [red[1] for red in dijelovi["TIME_WINDOW_SECTION"]],
        "do": [red[2] for red in dijelovi["TIME_WINDOW_SECTION"]],
        "istovar": [0] + [float(zaglavlje["SERVICE_TIME"])] * (n - 1),
        "smiju": [set(vozila)] * n,
    }


def provjeri_objavljeno(naziv):
    # Objavljene rute moraju i kod nas dati objavljeni trosak
    instanca = ucitaj_benchmark(naziv)
    rjesenje = []
    with open("benchmark/" + INSTANCE[naziv][0] + ".sol", encoding="utf-8") as ulaz:
        for red in ulaz:
            if red.startswith("Route"):
                rjesenje.append(("vozilo", [int(x) for x in red.split(":")[1].split()]))
    trosak = round(ukupni_trosak(instanca, rjesenje), 1)
    isto = trosak == INSTANCE[naziv][2] and not provjeri(instanca, rjesenje)
    print("Objavljeno rjesenje", naziv, "- nas racun:", trosak,
          "- slaze se" if isto else "- NE SLAZE SE")


if __name__ == "__main__":
    preuzmi()
    for naziv in INSTANCE:
        if INSTANCE[naziv][1] is None:
            provjeri_objavljeno(naziv)

    os.makedirs("rezultati", exist_ok=True)
    with open("rezultati/benchmark.csv", "w", encoding="utf-8-sig", newline="") as izlaz:
        pisac = csv.writer(izlaz)
        pisac.writerow(["instanca", "algoritam", "seed", "trosak", "objavljeno"])
        for naziv in INSTANCE:
            instanca = ucitaj_benchmark(naziv)
            objavljeno = INSTANCE[naziv][2]
            print("---", naziv, "- najbolje objavljeno:", objavljeno)
            for ime, algoritam in ALGORITMI.items():
                troskovi = []
                for seed in range(1, BROJ_POKRETANJA + 1):
                    rjesenje = algoritam(instanca, seed, BROJ_OCJENA)
                    if provjeri(instanca, rjesenje):
                        pisac.writerow([naziv, ime, seed, "neuspjeh", objavljeno])
                        continue
                    trosak = round(ukupni_trosak(instanca, rjesenje), 2)
                    troskovi.append(trosak)
                    pisac.writerow([naziv, ime, seed, trosak, objavljeno])
                if not troskovi:
                    print(" ", ime + ": NEUSPJEH")
                    continue
                prosjek = sum(troskovi) / len(troskovi)
                print(" ", ime + ": uspjesno", len(troskovi), "od", BROJ_POKRETANJA,
                      "| prosjek", round(prosjek, 2),
                      "| najbolji", min(troskovi), "| najgori", max(troskovi),
                      "| losije za", round(100 * (prosjek / objavljeno - 1), 1), "%")
    print("Snimljeno: rezultati/benchmark.csv")