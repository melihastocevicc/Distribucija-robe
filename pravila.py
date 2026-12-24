import random

from pomocne import vazdusna_udaljenost

# Radno vrijeme centra, u minutama od ponoci
CENTAR_OD = 4 * 60    # 04:00
CENTAR_DO = 18 * 60   # 18:00

# Najmanji i najveci broj paleta za svaku velicinu marketa
PALETE = {"mali": (1, 3), "srednji": (3, 8), "veliki": (8, 16)}

# Vremenski prozori u satima
PROZORI_GUSTO = [(5, 9), (6, 10)]
PROZORI_OSTALO = [(6, 12), (7, 14), (8, 15)]


def odredi_velicinu(naziv, slucajno):
    # Ako velicina pise u nazivu, koristimo je
    naziv = naziv.lower()
    if "mini" in naziv:
        return "mali"
    if "hiper" in naziv:
        return "veliki"
    return slucajno.choices(["mali", "srednji", "veliki"], weights=[40, 40, 20])[0]


def dozvoljena_vozila(velicina, gusto):
    if velicina == "veliki":
        return "kombi kamion tegljac"
    if velicina == "srednji":
        return "kombi kamion" if gusto else "kombi kamion tegljac"
    return "kombi" if gusto else "kombi kamion"


def napravi_podatke(lokacije, seed):
    slucajno = random.Random(seed)
    marketi = lokacije[1:]
    rezultat = []
    for market in marketi:
        # Gusto naselje: bar 3 druga marketa na manje od 2 km
        susjedi = sum(1 for drugi in marketi
                      if drugi is not market
                      and vazdusna_udaljenost(market, drugi) < 2000)
        gusto = susjedi >= 3

        velicina = odredi_velicinu(market["naziv"], slucajno)
        palete = slucajno.randint(*PALETE[velicina])
        od, do = slucajno.choice(PROZORI_GUSTO if gusto else PROZORI_OSTALO)

        rezultat.append({
            "rb": market["rb"],
            "velicina": velicina,
            "gusto": "da" if gusto else "ne",
            "palete": palete,
            "od": od * 60,
            "do": do * 60,
            "istovar": 10 + 3 * palete,
            "vozila": dozvoljena_vozila(velicina, gusto),
        })
    return rezultat