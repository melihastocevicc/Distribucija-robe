import csv
import math
import os
import random

import requests

from model import ucitaj_redove
from pomocne import vazdusna_udaljenost
from pravila import dozvoljena_vozila, napravi_podatke

FOLDER = "instance/nova"
BINGO = "podaci/bingo_ocisceni.csv"
SERVER = "https://router.project-osrm.org/table/v1/driving/"
FAKTOR_TERETNA = 1.25   # isto kao u napraviInstance.py
NAJVISE_MARKETA = 80    # da jedan zahtjev ne optereti server
NAJDALJE_OD_PUTA = 1000  # metara
PROZOR = 4 * 60         # ako je unesen samo pocetak ili samo kraj prozora


# ---------- 1. LOKACIJE ----------

def izaberi_markete(centar, broj, krug_km, seed):
    # Slucajno bira stvarne Bingo markete u krugu oko centra
    u_krugu = [market for market in ucitaj_redove(BINGO)
               if vazdusna_udaljenost(centar, market) <= krug_km * 1000]
    return random.Random(seed).sample(u_krugu, min(broj, len(u_krugu)))


def uredi_lokacije(centar, marketi):
    # Isti oblik kao lokacije.csv u vlastitim instancama
    lokacije = []
    for rb, mjesto in enumerate([centar] + marketi):
        lat, lon = float(mjesto["lat"]), float(mjesto["lon"])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("koordinate nisu ispravne")
        lokacija = {"rb": rb}
        for kolona in ["osm_id", "naziv", "grad", "ulica", "broj"]:
            lokacija[kolona] = str(mjesto.get(kolona, ""))
        lokacija["lat"] = lat
        lokacija["lon"] = lon
        lokacije.append(lokacija)
    return lokacije


# ---------- 2. UDALJENOSTI I VREMENA ----------

def preuzmi_matrice(lokacije):
    # Isti servis i isti racun kao za vlastite instance
    koordinate = ";".join(str(m["lon"]) + "," + str(m["lat"]) for m in lokacije)
    odgovor = requests.get(
        SERVER + koordinate,
        params={"annotations": "distance,duration"},
        headers={"User-Agent": "studentski-projekat/1.0"},
        timeout=60,
    )
    odgovor.raise_for_status()
    podaci = odgovor.json()

    for rb, tacka in enumerate(podaci["sources"]):
        if tacka["distance"] > NAJDALJE_OD_PUTA:
            ime = "Centar" if rb == 0 else "Market " + str(rb)
            raise ValueError(ime + " je više od 1 km od najbližeg puta, pomjeri ga")
    if any(None in red for red in podaci["durations"] + podaci["distances"]):
        raise ValueError("između nekih mjesta ne postoji put")

    km = [[round(x / 1000, 3) for x in red] for red in podaci["distances"]]
    minute = [[round(round(x / 60, 2) * FAKTOR_TERETNA, 2) for x in red]
              for red in podaci["durations"]]
    return km, minute


# ---------- 3. PODACI O MARKETIMA I VOZILIMA ----------

def cijeli_broj(vrijednost, opis, najmanje, najvise):
    broj = int(vrijednost)
    if not najmanje <= broj <= najvise:
        raise ValueError(opis + " mora biti od " + str(najmanje) + " do " + str(najvise))
    return broj


def dodaj_unesene(podaci, uneseni):
    # Slucajne podatke zamjenjuje onima koje je korisnik unio
    for red, unos in zip(podaci, uneseni):
        ime = "Market " + str(red["rb"]) + ": "
        if unos.get("palete"):
            red["palete"] = cijeli_broj(unos["palete"], ime + "broj paleta", 1, 100)
            red["velicina"] = ("mali" if red["palete"] <= 3
                               else "srednji" if red["palete"] <= 8 else "veliki")
            red["istovar"] = 10 + 3 * red["palete"]
            red["vozila"] = dozvoljena_vozila(red["velicina"], red["gusto"] == "da")
        if unos.get("istovar"):
            red["istovar"] = cijeli_broj(unos["istovar"], ime + "istovar", 1, 600)
        if unos.get("vozila"):
            red["vozila"] = unos["vozila"]

        od, do = unos.get("od"), unos.get("do")  # minute od ponoci ili None
        if od is not None or do is not None:
            red["od"] = od if od is not None else max(0, do - PROZOR)
            red["do"] = do if do is not None else min(24 * 60, od + PROZOR)
            if red["od"] >= red["do"]:
                raise ValueError(ime + "prozor mora početi prije nego što se završi")


def uredi_vozila(unesena, podaci, seed):
    slucajno = random.Random(seed)
    vozila = []
    for tip, unos in unesena.items():
        vozilo = {
            "tip": tip,
            "broj": unos["broj"],
            "kapacitet": float(unos["kapacitet"]),
            "fiksni": float(unos["fiksni"]),
            "po_km": float(unos["po_km"]),
        }
        if vozilo["kapacitet"] <= 0 or vozilo["fiksni"] < 0 or vozilo["po_km"] < 0:
            raise ValueError("podaci o vozilu " + tip + " nisu ispravni")

        if unos["broj"] == "":
            # Najmanje koliko treba za markete kojima je ovo najvece dozvoljeno
            # vozilo, a najvise duplo toliko
            palete = sum(m["palete"] for m in podaci if m["vozila"].split()[-1] == tip)
            treba = math.ceil(palete / vozilo["kapacitet"])
            vozilo["broj"] = slucajno.randint(treba + 1, 2 * treba + 1)
        else:
            vozilo["broj"] = cijeli_broj(unos["broj"], "broj vozila " + tip, 0, 200)
        vozila.append(vozilo)
    return vozila


# ---------- 4. SNIMANJE ----------

def snimi(naziv, redovi):
    with open(FOLDER + "/" + naziv + ".csv", "w",
              encoding="utf-8-sig", newline="") as datoteka:
        csv.writer(datoteka).writerows(redovi)


def snimi_tabelu(naziv, rjecnici):
    snimi(naziv, [rjecnici[0].keys()] + [red.values() for red in rjecnici])


def napravi_instancu(centar, marketi, vozila, seed):
    if not centar:
        raise ValueError("prvo postavi distributivni centar")
    cijeli_broj(len(marketi), "broj marketa", 1, NAJVISE_MARKETA)

    lokacije = uredi_lokacije(centar, marketi)
    podaci = napravi_podatke(lokacije, seed)
    dodaj_unesene(podaci, marketi)
    uredjena_vozila = uredi_vozila(vozila, podaci, seed)
    km, minute = preuzmi_matrice(lokacije)

    # Snimamo tek kad je sve ispravno
    os.makedirs(FOLDER, exist_ok=True)
    snimi_tabelu("lokacije", lokacije)
    snimi_tabelu("marketi", podaci)
    snimi_tabelu("vozila", uredjena_vozila)
    snimi("km", km)
    snimi("minute", minute)
