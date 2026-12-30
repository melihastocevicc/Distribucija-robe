# Dokumentacija podataka

Lokacije, udaljenosti i vremena vožnje su preuzeti. Količine robe, vremenski prozori,
istovar, ograničenja pristupa i flota nisu javno dostupni, pa su određeni po pravilima
koja su ovdje obrazložena.

## 1. Instance

| | Mala | Velika |
|---|---|---|
| Marketi | 25 | 104 |
| Koji marketi | 25 najbližih centru | svi do kojih se može otići i vratiti za najviše 7 h automobilom |
| Ukupno paleta | 159 | 640 |
| Kombi / kamion / tegljač | 8 / 5 / 4 | 16 / 20 / 18 |
| Kapacitet svih vozila | 262 palete | 1034 palete |

Obje instance imaju dopustivo rješenje: oba algoritma su ga našla u svih 20 pokretanja
(`rezultati/vlastite_instance.csv`).

## 2. Lokacije

**Marketi**
- Izvor: OpenStreetMap, preko Overpass servisa, objekti `shop=supermarket` u granicama
  BiH. Preuzeto 24. 12. 2026.
- Preuzeto je 1157 supermarketa, od toga 129 Bingo marketa (naziv ili brend sadrži
  „bingo“).
- Kad su dva Binga bliža od 200 m, zadržan je jedan, jer je vjerovatno isti market
  upisan dva puta. Ostalo je 120 marketa.
- OpenStreetMap uređuju volonteri, pa neki market može nedostajati. Mnogim marketima
  nedostaju grad i ulica. Ta polja su ostavljena prazna, a za računanje se koriste
  koordinate.

**Distributivni centar**
- Bingo, Bosanska Poljana bb, Tuzla (44.514447, 18.584353).
- Adresa je iz medijskih objava, a koordinate su očitane s Google Maps.

## 3. Udaljenosti i vremena vožnje

- Izvor: OSRM servis (router.project-osrm.org), koji računa po stvarnim putevima iz
  OpenStreetMapa. Preuzeto 24. 12. 2026.
- Udaljenost i vrijeme od A do B i od B do A su posebni podaci i mogu se razlikovati.
- OSRM računa vrijeme za automobil. Pretpostavka je da teretno vozilo vozi 25% duže, pa
  su vremena u instancama pomnožena sa 1,25.
- Marketi do kojih vožnja tamo i nazad traje više od 7 h automobilom su izostavljeni.
  Sa 7 h je najduža vožnja teretnim vozilom 8,7 h, što je ispod 9 h dnevne vožnje iz
  Uredbe EU 561/2006.

### Provjera

Poređenje s vazdušnom udaljenošću (`provjeriMatrice.py`), 14.382 para:

- cesta je u prosjeku 1,53 puta duža od vazdušne linije (od 1,02 do 3,53),
- nijedna cesta nije kraća od vazdušne linije,
- prosječna brzina automobila je 56,3 km/h.

Ručna provjera pet ruta od centra, Google Maps, automobil, prva ponuđena ruta. Redni
brojevi su iz `podaci/lokacije_velika.csv`:

| Market | OSRM | Google Maps |
|---|---|---|
| 1 | 2,4 km, 6 min | 2,5 km, 5 min |
| 25 | 11,7 km, 18 min | 11,8 km, 17 min |
| 60 | 122,3 km, 130 min | 126 km, 134 min |
| 90 | 104,4 km, 97 min | 103 km, 91 min |
| 120 | 309,6 km, 291 min | 304 km, 277 min |

Kilometri se razlikuju najviše 5%, pa su podaci upotrebljivi.

## 4. Podaci o marketima

Pravila su u `pravila.py`. Slučajni izbor koristi seed 2026, pa se uvijek dobiju isti
podaci. Ista pravila koristi i nova instanca u aplikaciji.

| Podatak | Pravilo | Zašto |
|---|---|---|
| Veličina | „mini“ u nazivu je mali, „hiper“ je veliki; ostali slučajno: 40% mali, 40% srednji, 20% veliki | stvarna veličina nije poznata, a velikih marketa je manje |
| Količina | mali 1 do 3 palete, srednji 3 do 8, veliki 8 do 16 | veći market prodaje više robe |
| Gusto naselje | bar 3 druga Binga na manje od 2 km vazdušno | gdje su prodavnice zbijene, vjerovatno je grad |
| Prozor, gusto naselje | 5 do 9 ili 6 do 10 h | roba stiže prije gužve i kupaca |
| Prozor, ostali | 6 do 12, 7 do 14 ili 8 do 15 h | ima više prostora, pa se roba može primiti i kasnije |
| Istovar | 10 min + 3 min po paleti | 10 min je za parkiranje i papire |

Vozila koja smiju doći do marketa:

| Market | U gustom naselju | Drugdje |
|---|---|---|
| Mali | kombi | kombi, kamion |
| Srednji | kombi, kamion | sva vozila |
| Veliki | sva vozila | sva vozila |

Razlog su uske ulice i malo mjesta za okretanje velikog vozila. Kod velikih marketa se
pretpostavlja da imaju prostor za istovar.

Radno vrijeme centra je od 4 do 18 h, da vozila stignu na najranije prozore i vrate se
s najdaljih ruta.

## 5. Vozila

| | Kombi | Kamion | Tegljač |
|---|---|---|---|
| Kapacitet (euro palete) | 5 | 18 | 33 |
| Potrošnja na 100 km | 11 l | 21,4 l | 33,1 l |
| Gorivo po km | 0,37 KM | 0,73 KM | 1,13 KM |
| Održavanje i gume po km | 0,10 KM | 0,20 KM | 0,30 KM |
| **Trošak po km** | **0,47 KM** | **0,93 KM** | **1,43 KM** |
| **Fiksni trošak po danu** | **100 KM** | **160 KM** | **240 KM** |

Gorivo po km = potrošnja / 100 × 3,40 KM.

**Preuzeto**
- Cijena dizela 3,40 KM/l, prosjek za BiH 22. 12. 2026.
  ([Zvornik Danas](https://www.zvornikdanas.com/2026/12/cijene-goriva-bih-dizel-pojeftinio-pumpe/))
- Potrošnja kamiona i tegljača
  ([ICCT](https://theicct.org/publication/fuel-efficiency-technology-in-european-heavy-duty-vehicles-baseline-and-potential-for-the-2020-2030-timeframe/)),
  tipična evropska vozila iz 2015.
- Kapacitet kamiona i tegljača
  ([Emons](https://www.emons.de/en/news/europalette-masse-gewicht-paletten-im-lkw),
  [Eurosender](https://blog.eurosender.com/how-many-pallets-truckload))

**Pretpostavljeno**
- Kapacitet i potrošnja kombija, održavanje i fiksni trošak (dnevnica vozača i trošak
  vozila).
- Broj vozila je izabran tako da roba zauzima oko 60% ukupnog kapaciteta, jer vozila
  zbog vremenskih prozora ne mogu uvijek biti puna.
- Cestarine nisu uračunate, jer ih osnovni model ne traži.

## 6. Benchmark instance

- C101, C208, R101, R208 i RC108: Solomon (1987), jedan tip vozila.
- C101A, R101A i RC208A: lokacije i prozori Solomonovih instanci C101, R101 i RC208, s heterogenom flotom i troškovima A, Liu i
  Shen (1999).
- Datoteke su u folderu `benchmark/`. Adresa s koje su preuzete i najbolja objavljena
  rješenja su u `benchmark.py`.

- Izvor najboljih rješenja za C101, C208, R101, R208 i RC108: `.sol` datoteke iz iste zbirke.
- Izvor najboljih rješenja za C101A, R101A i RC208A: Koc, Bektas, Jabali, Laporte (2015),
  Computers & Operations Research 64, 11-27.

## 7. Format

Sve tabele su CSV sa zarezom, a decimale se pišu s tačkom. Lokacija 0 je uvijek centar.
Folderi `instance/mala` i `instance/velika` imaju iste datoteke:

| Datoteka | Sadržaj |
|---|---|
| `lokacije.csv` | `rb`, `osm_id`, `naziv`, `grad`, `ulica`, `broj`, `lat`, `lon` |
| `marketi.csv` | `rb`, `velicina`, `gusto`, `palete`, `od`, `do`, `istovar`, `vozila` |
| `vozila.csv` | `tip`, `broj`, `kapacitet`, `fiksni` (KM), `po_km` (KM) |
| `km.csv` | matrica udaljenosti u kilometrima |
| `minute.csv` | matrica vremena vožnje u minutama, za teretno vozilo |

- `od` i `do` su minute od ponoći (300 je 05:00), a `istovar` je u minutama.
- `vozila` je spisak dozvoljenih tipova, odvojen razmakom.
- U matricama je red polazište, a kolona odredište. Nemaju zaglavlje.
- U `marketi.csv` nema reda za centar, pa brojanje počinje od 1.

Folder `podaci/` sadrži ono od čega su instance napravljene. Matrice `minute_*.csv` u
njemu su za automobil, prije množenja sa 1,25.
