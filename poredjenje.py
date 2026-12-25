import csv
import os
import time

from algoritmi import ALGORITMI
from model import provjeri, ucitaj_instancu, ukupni_trosak

BROJ_POKRETANJA = 20
BROJ_OCJENA = 100000

os.makedirs("rezultati", exist_ok=True)
svi_redovi = []

for naziv in ["mala", "velika"]:
    instanca = ucitaj_instancu(naziv)
    troskovi = {ime: [] for ime in ALGORITMI}

    for ime, algoritam in ALGORITMI.items():
        start = time.time()
        for seed in range(1, BROJ_POKRETANJA + 1):
            rjesenje = algoritam(instanca, seed, BROJ_OCJENA)
            if provjeri(instanca, rjesenje):
                trosak = None  # nedopustivo rjesenje je neuspjeh
            else:
                trosak = round(ukupni_trosak(instanca, rjesenje), 2)
            troskovi[ime].append(trosak)
            svi_redovi.append([naziv, ime, seed, trosak])
        sekunde = (time.time() - start) / BROJ_POKRETANJA

        uspjesni = [t for t in troskovi[ime] if t is not None]
        print(naziv, "|", ime)
        print("  Uspjesnih pokretanja:", len(uspjesni), "od", BROJ_POKRETANJA)
        if uspjesni:
            print("  Prosjek:", round(sum(uspjesni) / len(uspjesni), 2), "KM")
            print("  Najbolji:", min(uspjesni), "KM")
            print("  Najgori:", max(uspjesni), "KM")
        print("  Prosjecno trajanje:", round(sekunde, 2), "s")

    # Za svaki seed gledamo koji je algoritam dao manji trosak
    prvi, drugi = ALGORITMI
    pobjede_prvog = 0
    pobjede_drugog = 0
    for a, b in zip(troskovi[prvi], troskovi[drugi]):
        if a is None or b is None:
            continue
        if a < b:
            pobjede_prvog += 1
        elif b < a:
            pobjede_drugog += 1
    print(naziv, "| bolji:", prvi, pobjede_prvog, "puta,", drugi, pobjede_drugog, "puta")

with open("rezultati/vlastite_instance.csv", "w",
          encoding="utf-8-sig", newline="") as datoteka:
    pisac = csv.writer(datoteka)
    pisac.writerow(["instanca", "algoritam", "seed", "trosak"])
    pisac.writerows(svi_redovi)
print("Snimljeno: rezultati/vlastite_instance.csv")