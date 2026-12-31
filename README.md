# Distribucija robe po BiH

Projekat A iz predmeta Uvod u vještačku inteligenciju (KN210), 2026/2027.

Distributivni centar u Tuzli svakog jutra šalje robu u Bingo markete. Program
određuje koje vozilo ide do kojih marketa i kojim redom, tako da roba stigne na
vrijeme, a ukupni trošak bude što manji. Problem rješavaju dva algoritma:
**simulirano kaljenje** i **tabu pretraga**.

**Aplikacija radi i bez instalacije: https://melihastocevicc.github.io/Distribucija-robe/**

**Seminarski rad: [docs/seminarski-rad-distribucija-robe-BiH.pdf](docs/seminarski-rad-distribucija-robe-BiH.pdf)**

**Video prikaz aplikacije: [YouTube]https://youtu.be/-P34Sx_EkPk**

Tu isti Python kod radi u browseru, pomoću alata [Pyodide](https://pyodide.org). Stranica se sama
objavi poslije svakog `git push` (folder `online/` i `.github/workflows/stranica.yml`).

## Pokretanje na Windowsu

Potreban je Python 3.13. Komande se pokreću u PowerShellu, u folderu projekta.

1. Napraviti i uključiti virtuelno okruženje:

   ```
   py -3.13 -m venv .venv
   .venv\Scripts\activate
   ```

2. Instalirati biblioteke:

   ```
   pip install -r requirements.txt
   ```

3. Pokrenuti aplikaciju i otvoriti http://127.0.0.1:5000

   ```
   python aplikacija.py
   ```

Aplikacija se gasi sa `Ctrl + C`.

## Šta se može u aplikaciji

- **Cijela BiH** i **Okolina Tuzle**: velika instanca (104 marketa) i mala (25).
- **Nova instanca** (dno stranice): centar i marketi se postavljaju klikom na mapu,
  ili se zada broj marketa i područje. Prazna polja se popunjavaju slučajno.
- **Provjera algoritama** (dno stranice): benchmark instance iz literature.
- **Postavke i poređenje** (dno stranice): parametri i oba algoritma jedan pored drugog.
- Klik na vozilo prikazuje njegovu rutu i raspored.

Internet je potreban za novu instancu i za crtanje ruta po stvarnim putevima. Bez
interneta se rute vlastitih instanci crtaju ravnim linijama, a trošak i raspored su
isti, jer su matrice udaljenosti sačuvane u projektu.

## Ponavljanje eksperimenata

```
python poredjenje.py
python benchmark.py
```

| Skripta | Pokretanja po algoritmu | Rezultat |
|---|---|---|
| `poredjenje.py` | 20 (seed 1 do 20) | `rezultati/vlastite_instance.csv` |
| `benchmark.py` | 10 (seed 1 do 10) | `rezultati/benchmark.csv` |

Prva skripta traje oko minutu, a druga nekoliko minuta. Oba algoritma u svakom pokretanju imaju isti broj ocjena, 100.000. Isti seed uvijek
daje isti rezultat.

## Kako su nastali podaci

Podaci su već u projektu, pa ove skripte **nije potrebno pokretati**. Redoslijed je:

| Skripta | Šta radi |
|---|---|
| `preuzmi_markete.py` | preuzima supermarkete u BiH s OpenStreetMapa |
| `izdvojiBingo.py` | izdvaja Bingo markete |
| `provjeriDuplikate.py` | ispisuje parove marketa bliže od 200 m |
| `ocistiBingo.py` | od takvih marketa zadržava jedan |
| `napravilokacije.py` | dodaje distributivni centar |
| `preuzmiUdaljenosti.py` | preuzima udaljenosti i vremena vožnje s OSRM servisa |
| `napraviMatrice.py` | slaže ih u matrice |
| `provjeriMatrice.py`, `provjeriVremena.py` | provjeravaju matrice |
| `napraviInstance.py` | pravi malu i veliku instancu |
| `dodajPodatke.py` | dodaje količine, vremenske prozore, istovar i vozila |

`preuzmi_markete.py` bi preuzeo današnje stanje mape, pa bi se podaci razlikovali od
onih u projektu.

## Šta je gdje

| Fajl ili folder | Sadržaj |
|---|---|
| `algoritmi.py` | simulirano kaljenje i tabu pretraga |
| `model.py` | učitavanje instance, raspored, trošak i provjera ograničenja |
| `pravila.py` | pravila za podatke koji nisu javno dostupni |
| `pomocne.py` | računanje vazdušne udaljenosti |
| `novaInstanca.py` | pravljenje nove instance iz aplikacije |
| `aplikacija.py` | web aplikacija (Flask) |
| `templates/`, `static/` | izgled aplikacije i mapa |
| `podaci/` | preuzete lokacije i matrice svih marketa |
| `instance/` | mala i velika instanca, s matricama udaljenosti i vremena |
| `benchmark/` | benchmark instance |
| `rezultati/` | rezultati svih pokretanja |
| `PODACI.md` | izvori podataka, pravila i pretpostavke |
| `DNEVNIK.md` | dnevnik odluka |

## Izvori

- Lokacije marketa: OpenStreetMap, © OpenStreetMap contributors, licenca ODbL
- Udaljenosti, vremena i rute: OSRM (project-osrm.org)
- Karta BiH u aplikaciji: Natural Earth
- Imena najbližih mjesta: GeoNames, licenca CC BY 4.0
- Prikaz mape: Leaflet 1.9.4
- Benchmark: Solomon (1987), Liu i Shen (1999). Adresa s koje su instance
  preuzete je na vrhu fajla `benchmark.py`.
