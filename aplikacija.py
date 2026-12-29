import time

import requests
from flask import Flask, jsonify, render_template, request

from algoritmi import simulirano_kaljenje, tabu_pretraga
from benchmark import INSTANCE, ucitaj_benchmark
from model import (duzina_rute, provjeri, raspored, ucitaj_instancu,
                   ucitaj_redove, ukupni_trosak, vrijeme_rute)
from novaInstanca import NAJVISE_MARKETA, izaberi_markete, napravi_instancu

app = Flask(__name__)
app.json.sort_keys = False

VLASTITE = ["mala", "velika"]

# Kako se polja zovu u porukama o gresci
NAZIVI = {
    "broj_ocjena": "broj ocjena", "t_pocetna": "početna temperatura",
    "t_krajnja": "krajnja temperatura", "broj_susjeda": "broj susjeda",
    "trajanje": "trajanje zabrane", "broj": "broj marketa", "krug": "krug u km",
}


def ucitaj(naziv):
    if naziv in VLASTITE or naziv == "nova":
        return ucitaj_instancu(naziv)
    if naziv in INSTANCE:
        return ucitaj_benchmark(naziv)
    raise ValueError("Nepoznata instanca: " + str(naziv))


def opisi_mjesta(inst):
    # Podaci o svakom mjestu koje stranica prikazuje na mapi
    mjesta = []
    for i in range(len(inst["palete"])):
        if "lokacije" in inst:
            lokacija = inst["lokacije"][i]
            x, y = float(lokacija["lat"]), float(lokacija["lon"])
            naziv = lokacija["naziv"]
            adresa = " ".join([lokacija["ulica"], lokacija["broj"]]).strip()
            if lokacija["grad"]:
                adresa = (adresa + ", " + lokacija["grad"]).strip(", ")
        else:
            y, x = inst["tacke"][i]
            naziv = "Kupac" if i > 0 else "Centar"
            adresa = ""
        mjesta.append({
            "x": x, "y": y, "naziv": naziv, "adresa": adresa,
            "palete": inst["palete"][i], "od": inst["od"][i], "do": inst["do"][i],
            "istovar": inst["istovar"][i],
            "vozila": [tip for tip in inst["vozila"] if tip in inst["smiju"][i]],
        })
    return mjesta


def opisi_rutu(inst, tip, marketi):
    # Vozilo krece sto kasnije moze, da ne ceka bez potrebe
    povratak = raspored(inst, marketi)[1]
    istovar = sum(inst["istovar"][m] for m in marketi)
    polazak = povratak - vrijeme_rute(inst, marketi) - istovar
    kasnije = dict(inst, od=[polazak] + inst["od"][1:])
    stanice, povratak = raspored(kasnije, marketi)
    return {
        "tip": tip,
        "teret": sum(inst["palete"][m] for m in marketi),
        "kapacitet": inst["vozila"][tip]["kapacitet"],
        "km": duzina_rute(inst, marketi),
        "polazak": polazak,
        "povratak": povratak,
        "stanice": [{"market": m, "dolazak": dolazak, "pocetak": pocetak}
                    for m, dolazak, pocetak in stanice],
    }


@app.get("/")
def pocetna():
    return render_template(
        "index.html",
        vlastite=VLASTITE,
        benchmark=list(INSTANCE),
        vozila=ucitaj_redove("instance/mala/vozila.csv"),
        najvise=NAJVISE_MARKETA,
    )


@app.get("/instanca/<naziv>")
def prikazi_instancu(naziv):
    inst = ucitaj(naziv)
    return jsonify({
        "naziv": naziv,
        "geografska": "lokacije" in inst,
        "mjesta": opisi_mjesta(inst),
        "vozila": inst["vozila"],
        "objavljeno": INSTANCE[naziv][2] if naziv in INSTANCE else None,
    })


def procitaj_broj(podaci, naziv, najmanje, najvise, vrsta=int):
    broj = vrsta(podaci[naziv])
    if not najmanje <= broj <= najvise:
        raise ValueError(NAZIVI.get(naziv, naziv) + " mora biti od " + str(najmanje) + " do " + str(najvise))
    return broj


@app.post("/postavi")
def postavi():
    # Sama postavlja stvarne Bingo markete u krugu oko centra
    podaci = request.get_json()
    return jsonify(izaberi_markete(
        podaci["centar"],
        procitaj_broj(podaci, "broj", 1, NAJVISE_MARKETA),
        procitaj_broj(podaci, "krug", 1, 400),
        procitaj_broj(podaci, "seed", 0, 1000000),
    ))


@app.post("/nova")
def nova():
    podaci = request.get_json()
    seed = procitaj_broj(podaci, "seed", 0, 1000000)
    napravi_instancu(podaci["centar"], podaci["marketi"], podaci["vozila"], seed)
    return prikazi_instancu("nova")


@app.post("/rijesi")
def rijesi():
    podaci = request.get_json()
    inst = ucitaj(podaci["instanca"])
    seed = procitaj_broj(podaci, "seed", 0, 1000000)
    broj_ocjena = procitaj_broj(podaci, "broj_ocjena", 1000, 2000000)

    start = time.time()
    if podaci["algoritam"] == "kaljenje":
        t_pocetna = procitaj_broj(podaci, "t_pocetna", 0.01, 100000, float)
        t_krajnja = procitaj_broj(podaci, "t_krajnja", 0.001, t_pocetna, float)
        rjesenje = simulirano_kaljenje(inst, seed, broj_ocjena, t_pocetna, t_krajnja)
    else:
        broj_susjeda = procitaj_broj(podaci, "broj_susjeda", 1, 1000)
        trajanje = procitaj_broj(podaci, "trajanje", 0, 1000)
        rjesenje = tabu_pretraga(inst, seed, broj_ocjena, broj_susjeda, trajanje)

    rute = [opisi_rutu(inst, tip, marketi) for tip, marketi in rjesenje]
    return jsonify({
        "greske": provjeri(inst, rjesenje),
        "trosak": ukupni_trosak(inst, rjesenje),
        "km": sum(ruta["km"] for ruta in rute),
        "sekunde": time.time() - start,
        "vozila": {tip: sum(1 for r in rute if r["tip"] == tip) for tip in inst["vozila"]},
        "rute": rute,
    })


@app.errorhandler(ValueError)
@app.errorhandler(KeyError)
def neispravan_unos(greska):
    return jsonify({"greska": "Neispravan unos: " + str(greska)}), 400


@app.errorhandler(requests.exceptions.RequestException)
def servis_ne_radi(greska):
    return jsonify({"greska": "Servis za puteve ne odgovara. Sačekaj minutu i pokušaj ponovo."}), 502


if __name__ == "__main__":
    app.run(port=5000)
