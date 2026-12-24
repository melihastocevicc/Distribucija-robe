import math
import random
import time

from model import (ispisi, pocetno_rjesenje, provjeri, ruta_moze,
                   trosak_rute, ucitaj_instancu, ukupni_trosak)


# ---------- 1. MALE PROMJENE RJESENJA ----------
# Svaka funkcija vraca rjecnik {broj rute: nova ruta}, samo za rute koje se mijenjaju

def premjesti_market(inst, rjesenje, slucajno):
    # Jedan market prelazi na drugo mjesto, mozda i u novo vozilo
    a = slucajno.randrange(len(rjesenje))
    tip_a, ruta_a = rjesenje[a]
    market = slucajno.choice(ruta_a)
    ostatak = [m for m in ruta_a if m != market]

    b = slucajno.randrange(len(rjesenje) + 1)
    if b == len(rjesenje):
        return {a: (tip_a, ostatak), b: (slucajno.choice(list(inst["vozila"])), [market])}
    if b == a:
        mjesto = slucajno.randint(0, len(ostatak))
        return {a: (tip_a, ostatak[:mjesto] + [market] + ostatak[mjesto:])}
    tip_b, ruta_b = rjesenje[b]
    mjesto = slucajno.randint(0, len(ruta_b))
    return {a: (tip_a, ostatak), b: (tip_b, ruta_b[:mjesto] + [market] + ruta_b[mjesto:])}


def zamijeni_markete(inst, rjesenje, slucajno):
    # Dva marketa iz razlicitih ruta zamijene mjesta
    if len(rjesenje) < 2:
        return {}
    a, b = slucajno.sample(range(len(rjesenje)), 2)
    tip_a, ruta_a = rjesenje[a]
    tip_b, ruta_b = rjesenje[b]
    i = slucajno.randrange(len(ruta_a))
    j = slucajno.randrange(len(ruta_b))
    return {a: (tip_a, ruta_a[:i] + [ruta_b[j]] + ruta_a[i + 1:]),
            b: (tip_b, ruta_b[:j] + [ruta_a[i]] + ruta_b[j + 1:])}


def zamijeni_krajeve(inst, rjesenje, slucajno):
    # Dvije rute se presijeku i zamijene zavrsne dijelove
    if len(rjesenje) < 2:
        return {}
    a, b = slucajno.sample(range(len(rjesenje)), 2)
    tip_a, ruta_a = rjesenje[a]
    tip_b, ruta_b = rjesenje[b]
    i = slucajno.randint(0, len(ruta_a))
    j = slucajno.randint(0, len(ruta_b))
    return {a: (tip_a, ruta_a[:i] + ruta_b[j:]),
            b: (tip_b, ruta_b[:j] + ruta_a[i:])}


def promijeni_vozilo(inst, rjesenje, slucajno):
    # Ista ruta, ali je vozi drugi tip vozila
    a = slucajno.randrange(len(rjesenje))
    return {a: (slucajno.choice(list(inst["vozila"])), rjesenje[a][1])}


PROMJENE = [premjesti_market, zamijeni_markete, zamijeni_krajeve, promijeni_vozilo]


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