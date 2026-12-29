import math
import random
import time

from model import (ispisi, pocetno_rjesenje, provjeri, ruta_moze,
                   trosak_rute, ucitaj_instancu, ukupni_trosak)


# ---------- 1. MALE PROMJENE RJESENJA ----------
# Svaka funkcija vraca rjecnik {broj rute: nova ruta}, samo za rute koje se mijenjaju

BROJ_BLISKIH = 15


def dodaj_bliske(inst):
    # Za svaki market pamtimo 15 najblizih marketa (racuna se samo jednom)
    if "bliski" in inst:
        return
    marketi = range(1, len(inst["palete"]))
    inst["bliski"] = [[]]
    for a in marketi:
        ostali = [b for b in marketi if b != a]
        ostali.sort(key=lambda b: inst["km"][a][b])
        inst["bliski"].append(ostali[:BROJ_BLISKIH])


def nadji(rjesenje, market):
    # Vraca broj rute i mjesto na kojem se market nalazi
    for broj, (tip, marketi) in enumerate(rjesenje):
        if market in marketi:
            return broj, marketi.index(market)


def izaberi_par(inst, rjesenje, slucajno):
    # Slucajan market i jedan njemu blizak market
    dodaj_bliske(inst)
    broj = slucajno.randrange(len(rjesenje))
    mjesto = slucajno.randrange(len(rjesenje[broj][1]))
    bliski = inst["bliski"][rjesenje[broj][1][mjesto]]
    if not bliski:  # instanca ima samo jedan market
        return broj, mjesto, None
    blizak = slucajno.choice(bliski)
    return broj, mjesto, nadji(rjesenje, blizak)


def premjesti_markete(inst, rjesenje, slucajno):
    # Do tri uzastopna marketa prelaze pored bliskog marketa ili u novo vozilo
    a, i, drugi = izaberi_par(inst, rjesenje, slucajno)
    tip_a, ruta_a = rjesenje[a]
    koliko = slucajno.randint(1, 3)
    dio = ruta_a[i:i + koliko]
    ostatak = ruta_a[:i] + ruta_a[i + koliko:]

    if slucajno.random() < 0.1:
        tip = slucajno.choice(list(inst["vozila"]))
        return {a: (tip_a, ostatak), len(rjesenje): (tip, dio)}
    if drugi is None:
        return {}
    b, j = drugi
    blizak = rjesenje[b][1][j]
    if blizak in dio:
        return {}
    tip_b, ruta_b = rjesenje[b]
    if a == b:
        ruta_b = ostatak
    mjesto = ruta_b.index(blizak) + slucajno.randint(0, 1)  # ispred ili iza
    nova = ruta_b[:mjesto] + dio + ruta_b[mjesto:]
    if a == b:
        return {a: (tip_a, nova)}
    return {a: (tip_a, ostatak), b: (tip_b, nova)}


def zamijeni_markete(inst, rjesenje, slucajno):
    # Market i njemu blizak market zamijene mjesta
    a, i, drugi = izaberi_par(inst, rjesenje, slucajno)
    if drugi is None:
        return {}
    b, j = drugi
    tip_a, ruta_a = rjesenje[a]
    tip_b, ruta_b = rjesenje[b]
    if a == b:
        nova = list(ruta_a)
        nova[i], nova[j] = nova[j], nova[i]
        return {a: (tip_a, nova)}
    return {a: (tip_a, ruta_a[:i] + [ruta_b[j]] + ruta_a[i + 1:]),
            b: (tip_b, ruta_b[:j] + [ruta_a[i]] + ruta_b[j + 1:])}


def zamijeni_krajeve(inst, rjesenje, slucajno):
    # Poslije marketa nastavljamo bliskim marketom iz druge rute, a krajevi se zamijene
    a, i, drugi = izaberi_par(inst, rjesenje, slucajno)
    if drugi is None or drugi[0] == a:
        return {}
    b, j = drugi
    tip_a, ruta_a = rjesenje[a]
    tip_b, ruta_b = rjesenje[b]
    return {a: (tip_a, ruta_a[:i + 1] + ruta_b[j:]),
            b: (tip_b, ruta_b[:j] + ruta_a[i + 1:])}


def promijeni_vozilo(inst, rjesenje, slucajno):
    # Ista ruta, ali je vozi drugi tip vozila
    a = slucajno.randrange(len(rjesenje))
    return {a: (slucajno.choice(list(inst["vozila"])), rjesenje[a][1])}


PROMJENE = [premjesti_markete, zamijeni_markete, zamijeni_krajeve, promijeni_vozilo]


def primijeni(rjesenje, promjene):
    # Pravi novo rjesenje, a prazne rute izbacuje
    novo = list(rjesenje)
    for broj, ruta in promjene.items():
        if broj == len(novo):
            novo.append(ruta)
        else:
            novo[broj] = ruta
    return [ruta for ruta in novo if ruta[1]]


def ocijeni(inst, rjesenje, promjene):
    # Vraca promjenu troska, ili None ako promjena krsi neko ogranicenje
    for tip, marketi in promjene.values():
        if marketi and not ruta_moze(inst, tip, marketi):
            return None
    novo = primijeni(rjesenje, promjene)
    for tip in inst["vozila"]:
        if sum(1 for t, marketi in novo if t == tip) > inst["vozila"][tip]["broj"]:
            return None
    novi = sum(trosak_rute(inst, tip, marketi) for tip, marketi in promjene.values())
    stari = sum(trosak_rute(inst, *rjesenje[broj]) for broj in promjene
                if broj < len(rjesenje))
    return novi - stari


# ---------- 2. SIMULIRANO KALJENJE ----------

def simulirano_kaljenje(inst, seed, broj_ocjena=100000, t_pocetna=100, t_krajnja=1):
    slucajno = random.Random(seed)
    trenutno = pocetno_rjesenje(inst)
    if not trenutno:  # nijedan market se ne moze posjetiti
        return trenutno
    trosak = ukupni_trosak(inst, trenutno)
    najbolje, najbolji_trosak = trenutno, trosak

    for korak in range(broj_ocjena):
        # Temperatura se polako spusta od pocetne do krajnje
        temperatura = t_pocetna * (t_krajnja / t_pocetna) ** (korak / broj_ocjena)

        promjene = slucajno.choice(PROMJENE)(inst, trenutno, slucajno)
        razlika = ocijeni(inst, trenutno, promjene)
        if razlika is None:
            continue

        # Bolje uvijek prihvatamo, a losije samo ponekad
        if razlika <= 0 or slucajno.random() < math.exp(-razlika / temperatura):
            trenutno = primijeni(trenutno, promjene)
            trosak += razlika
            if trosak < najbolji_trosak - 0.001:
                najbolje, najbolji_trosak = trenutno, trosak
    return najbolje


# ---------- 3. TABU PRETRAGA ----------

def tabu_pretraga(inst, seed, broj_ocjena=100000, broj_susjeda=100, trajanje=10):
    slucajno = random.Random(seed)
    trenutno = pocetno_rjesenje(inst)
    if not trenutno:  # nijedan market se ne moze posjetiti
        return trenutno
    trosak = ukupni_trosak(inst, trenutno)
    najbolje, najbolji_trosak = trenutno, trosak
    zabranjeno = {}  # ruta -> do koje iteracije je zabranjena

    for iteracija in range(broj_ocjena // broj_susjeda):
        izabrano = None  # (promjena troska, promjene)

        # Od nekoliko slucajnih promjena trazimo najbolju dozvoljenu
        for i in range(broj_susjeda):
            promjene = slucajno.choice(PROMJENE)(inst, trenutno, slucajno)
            razlika = ocijeni(inst, trenutno, promjene)
            if razlika is None or not promjene:
                continue
            if all(broj < len(trenutno) and trenutno[broj] == ruta
                   for broj, ruta in promjene.items()):
                continue  # nista se nije promijenilo
            tabu = any(zabranjeno.get((tip, tuple(marketi)), -1) >= iteracija
                       for tip, marketi in promjene.values())
            novi_najbolji = trosak + razlika < najbolji_trosak - 0.001
            if tabu and not novi_najbolji:
                continue
            if izabrano is None or razlika < izabrano[0]:
                izabrano = (razlika, promjene)

        if izabrano is None:
            continue

        # Rute koje upravo napustamo su zabranjene neko vrijeme
        razlika, promjene = izabrano
        for broj in promjene:
            if broj < len(trenutno):
                tip, marketi = trenutno[broj]
                zabranjeno[(tip, tuple(marketi))] = iteracija + trajanje

        # Prelazimo na izabrano rjesenje, cak i ako je losije
        trenutno = primijeni(trenutno, promjene)
        trosak += razlika
        if trosak < najbolji_trosak - 0.001:
            najbolje, najbolji_trosak = trenutno, trosak
    return najbolje


# ---------- 4. POKRETANJE ----------

ALGORITMI = {
    "Simulirano kaljenje": simulirano_kaljenje,
    "Tabu pretraga": tabu_pretraga,
}

if __name__ == "__main__":
    for naziv in ["mala", "velika"]:
        instanca = ucitaj_instancu(naziv)
        pocetni = ukupni_trosak(instanca, pocetno_rjesenje(instanca))
        for ime, algoritam in ALGORITMI.items():
            start = time.time()
            rjesenje = algoritam(instanca, seed=1)
            print("===", ime + ",", round(time.time() - start, 1), "s ===")
            ispisi(instanca, rjesenje)
            if not provjeri(instanca, rjesenje):
                novi = ukupni_trosak(instanca, rjesenje)
                print("  Usteda:", round(100 * (pocetni - novi) / pocetni, 1), "%")
