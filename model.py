import csv

from pravila import CENTAR_DO, CENTAR_OD


# ---------- 1. UCITAVANJE ----------

def ucitaj_redove(putanja):
    with open(putanja, encoding="utf-8-sig") as datoteka:
        return list(csv.DictReader(datoteka))


def ucitaj_matricu(putanja):
    with open(putanja, encoding="utf-8-sig") as datoteka:
        return [[float(x) for x in red] for red in csv.reader(datoteka)]


def ucitaj_instancu(naziv):
    folder = "instance/" + naziv
    marketi = ucitaj_redove(folder + "/marketi.csv")
    vozila = {}
    for red in ucitaj_redove(folder + "/vozila.csv"):
        vozila[red["tip"]] = {
            "broj": int(red["broj"]),
            "kapacitet": float(red["kapacitet"]),
            "fiksni": float(red["fiksni"]),
            "po_km": float(red["po_km"]),
        }
    # Mjesto 0 u svakoj listi je centar, zato lista krece vrijednoscu za centar
    return {
        "naziv": naziv,
        "lokacije": ucitaj_redove(folder + "/lokacije.csv"),
        "km": ucitaj_matricu(folder + "/km.csv"),
        "minute": ucitaj_matricu(folder + "/minute.csv"),
        "vozila": vozila,
        "palete": [0] + [int(m["palete"]) for m in marketi],
        "od": [CENTAR_OD] + [int(m["od"]) for m in marketi],
        "do": [CENTAR_DO] + [int(m["do"]) for m in marketi],
        "istovar": [0] + [int(m["istovar"]) for m in marketi],
        "smiju": [set(vozila)] + [set(m["vozila"].split()) for m in marketi],
    }


# ---------- 2. TROSAK I RASPORED ----------
# Rjesenje je lista ruta. Ruta je par (tip vozila, lista marketa),
# na primjer: ("kombi", [3, 7, 1])

def duzina_rute(inst, marketi):
    km = inst["km"]
    ukupno = 0
    prethodni = 0
    for market in marketi:
        ukupno += km[prethodni][market]
        prethodni = market
    return ukupno + km[prethodni][0]


def vrijeme_rute(inst, marketi):
    # Voznja i cekanje bez istovara, ako vozilo krene sto kasnije moze
    stanice, povratak = raspored(inst, marketi)
    najkasnije = povratak
    sljedeci = 0
    for market in reversed(marketi):
        najkasnije -= inst["minute"][market][sljedeci] + inst["istovar"][market]
        najkasnije = min(najkasnije, inst["do"][market])
        sljedeci = market
    polazak = najkasnije - inst["minute"][0][sljedeci]
    return povratak - polazak - sum(inst["istovar"][m] for m in marketi)


def trosak_rute(inst, tip, marketi):
    if not marketi:
        return 0
    vozilo = inst["vozila"][tip]
    if inst.get("cilj") == "vrijeme":  # samo za Liu i Shen benchmark
        return vozilo["fiksni"] + vrijeme_rute(inst, marketi)
    return vozilo["fiksni"] + vozilo["po_km"] * duzina_rute(inst, marketi)



def ukupni_trosak(inst, rjesenje):
    return sum(trosak_rute(inst, tip, marketi) for tip, marketi in rjesenje)


def raspored(inst, marketi):
    # Vraca listu (market, dolazak, pocetak istovara) i vrijeme povratka
    vrijeme = inst["od"][0]
    prethodni = 0
    stanice = []
    for market in marketi:
        dolazak = vrijeme + inst["minute"][prethodni][market]
        pocetak = max(dolazak, inst["od"][market])
        stanice.append((market, dolazak, pocetak))
        vrijeme = pocetak + inst["istovar"][market]
        prethodni = market
    return stanice, vrijeme + inst["minute"][prethodni][0]


# ---------- 3. PROVJERA OGRANICENJA ----------

def ruta_moze(inst, tip, marketi):
    # Brza provjera jedne rute, koristi je algoritam
    if sum(inst["palete"][m] for m in marketi) > inst["vozila"][tip]["kapacitet"]:
        return False
    if any(tip not in inst["smiju"][m] for m in marketi):
        return False
    stanice, povratak = raspored(inst, marketi)
    if any(pocetak > inst["do"][m] for m, dolazak, pocetak in stanice):
        return False
    return povratak <= inst["do"][0]


def provjeri(inst, rjesenje):
    # Provjera cijelog rjesenja, vraca listu svih gresaka
    greske = []
    posjete = [0] * len(inst["palete"])
    koristeno = {tip: 0 for tip in inst["vozila"]}

    for broj, (tip, marketi) in enumerate(rjesenje, start=1):
        ruta = "Ruta " + str(broj) + " (" + tip + "): "
        koristeno[tip] += 1
        teret = sum(inst["palete"][m] for m in marketi)
        if teret > inst["vozila"][tip]["kapacitet"]:
            greske.append(ruta + "teret " + str(teret) + " je veci od kapaciteta")

        stanice, povratak = raspored(inst, marketi)
        for market, dolazak, pocetak in stanice:
            posjete[market] += 1
            if tip not in inst["smiju"][market]:
                greske.append(ruta + "vozilo ne smije do marketa " + str(market))
            if pocetak > inst["do"][market]:
                greske.append(ruta + "kasni kod marketa " + str(market))
        if povratak > inst["do"][0]:
            greske.append(ruta + "vraca se poslije radnog vremena centra")

    for market in range(1, len(posjete)):
        if posjete[market] != 1:
            greske.append("Market " + str(market) + " je posjecen "
                          + str(posjete[market]) + " puta")
    for tip in koristeno:
        if koristeno[tip] > inst["vozila"][tip]["broj"]:
            greske.append("Koristi se previse vozila tipa " + tip)
    return greske


# ---------- 4. POCETNO RJESENJE ----------

def pocetno_rjesenje(inst):
    # Prvo marketi do kojih smije najmanje vozila, pa oni s najvise robe
    redoslijed = sorted(
        range(1, len(inst["palete"])),
        key=lambda m: (len(inst["smiju"][m]), -inst["palete"][m]),
    )
    rjesenje = []
    for market in redoslijed:
        najbolji = None  # (dodatni trosak, broj rute, nova ruta)

        # Mogucnost 1: ubaciti market u postojecu rutu
        for broj, (tip, marketi) in enumerate(rjesenje):
            stari_trosak = trosak_rute(inst, tip, marketi)
            for mjesto in range(len(marketi) + 1):
                novi = marketi[:mjesto] + [market] + marketi[mjesto:]
                if ruta_moze(inst, tip, novi):
                    dodatno = trosak_rute(inst, tip, novi) - stari_trosak
                    if najbolji is None or dodatno < najbolji[0]:
                        najbolji = (dodatno, broj, (tip, novi))

        # Mogucnost 2: poslati novo vozilo, ako ih jos ima
        for tip in inst["vozila"]:
            koristeno = sum(1 for t, marketi in rjesenje if t == tip)
            if koristeno < inst["vozila"][tip]["broj"] and ruta_moze(inst, tip, [market]):
                dodatno = trosak_rute(inst, tip, [market])
                if najbolji is None or dodatno < najbolji[0]:
                    najbolji = (dodatno, None, (tip, [market]))

        if najbolji is None:
            continue  # market ostaje bez vozila, a provjeri() ce to prijaviti
        dodatno, broj, ruta = najbolji
        if broj is None:
            rjesenje.append(ruta)
        else:
            rjesenje[broj] = ruta
    return rjesenje


# ---------- 5. POKRETANJE ----------

def ispisi(inst, rjesenje):
    greske = provjeri(inst, rjesenje)
    print("Instanca:", inst["naziv"])
    if greske:
        print("  NEUSPJEH, rjesenje nije dopustivo:")
        for greska in greske:
            print("   -", greska)
        return
    print("  Sva ogranicenja su zadovoljena.")
    print("  Ukupni trosak:", round(ukupni_trosak(inst, rjesenje), 2), "KM")
    for tip in inst["vozila"]:
        koristeno = sum(1 for t, marketi in rjesenje if t == tip)
        print("  Vozila tipa", tip + ":", koristeno, "od", inst["vozila"][tip]["broj"])


if __name__ == "__main__":
    for naziv in ["mala", "velika"]:
        instanca = ucitaj_instancu(naziv)
        ispisi(instanca, pocetno_rjesenje(instanca))