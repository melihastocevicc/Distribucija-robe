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
- Preuzeto je 1156 supermarketa, od toga 129 Bingo marketa (naziv ili brend sadrži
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

- Mana: moguće je da je izostavljena i neka stvarna prodavnica.
## 24. 12. 2026: distributivni centar
- Razmatrano: Bingo centar u Tuzli i Bingo centar u Sarajevu.
- Izabrano: Tuzla, Bosanska Poljana bb.
- Zasto: tu je sjediste Binga, a osnovni model trazi jedan centar.
- Izvor: adresa iz medijskih objava (Klix, eKapija), a koordinate ocitane s Google Maps,
  oznaka "Bingo HQ and LC".

## 24. 12. 2026: mala i velika instanca
- Izabrano: mala ima 25 najblizih marketa, velika ima svih 120 ociscenih marketa, a kasnije je smanjena na 104.
- Zasto: mala predstavlja lokalnu dostavu, a velika dostavu po cijeloj BiH.
  Izbor po udaljenosti uvijek daje iste markete, pa se moze ponoviti.
- Napomena: vazdusna udaljenost koristi se samo za ovaj izbor, a ne za rute.

## 24. 12. 2026: udaljenosti i vremena voznje
- Izabrano: OSRM, jer racuna po stvarnim putevima iz OpenStreetMapa.
- Zasto: besplatan je i vraca i udaljenost i vrijeme, posebno za svaki smjer.
- Kako: 121 lokacija podijeljena je u grupe po 40, pa se salje 16 manjih zahtjeva.
  Svaki dio se odmah snima, pa se nakon prekida nastavlja gdje se stalo.
- Nedostatak: OSRM racuna vrijeme za automobil, pa za teretna vozila treba korekcija.

- Rucna provjera od centra (OSRM / Google Maps):
  - market 1: 2,4 km, 6 min / 2,5 km, 5 min
  - market 25: 11,7 km, 18 min / 11,8 km, 17 min
  - market 60: 122,3 km, 130 min / 126 km, 134 min
  - market 90: 104,4 km, 97 min / 103 km, 91 min
  - market 120: 309,6 km, 291 min / 304 km, 277 min
- Zakljucak: kilometri se razlikuju najvise 5%, pa su OSRM podaci upotrebljivi.
- Google Maps je ocitan dana 24.12. u 02:10 sati, prva ponudjena ruta, automobil.

## 24. 12. 2026: podaci o marketima
- Problem: kolicine, vremenski prozori, istovar i pristup nisu javno dostupni.
- Razmatrano: potpuno slucajni podaci ili pravila po velicini marketa i naselju.
- Izabrano: pravila, a slucajan izbor samo unutar njihovih granica, uz seed 2026.
- Zasto: podaci su realni i obrazlozeni, a isti seed uvijek daje iste podatke.
- Gusto naselje: bar 3 druga marketa na manje od 2 km. Tu se roba prima
  rano ujutro, a do malih marketa smije samo kombi.
- Istovar: 10 min + 3 min po paleti. Centar radi od 4 do 18 h.
- Nedostatak: gustina marketa je samo procjena, ne gleda stvarnu sirinu ulica.

## 24. 12. 2026: granica udaljenosti i brzina teretnih vozila
- Razmatrano: svih 120 marketa ili granica voznje tamo i nazad od 6, 7 ili 8 sati.
- Izabrano: najvise 7 sati automobilom, ostaju 104 marketa.
- Zasto: sa 6 h ostaje samo 99 marketa. Sa 8 h voznja teretnim vozilom traje 10 h,
  sto je vise od 9 h dnevne voznje (Uredba EU 561/2006).
- Pretpostavka: teretno vozilo je 25% sporije, pa se vremena mnoze sa 1,25.

## 24. 12. 2026: vozila
- Razmatrano: dva ili tri tipa vozila.
- Izabrano: kombi (5 paleta), kamion (18) i tegljac (33).
- Trosak po km: 0,47 / 0,93 / 1,43 KM. Fiksni trosak: 100 / 160 / 240 KM.
- Broj vozila: mala 8/5/4, velika 16/20/18. Roba zauzima oko 60% kapaciteta.
- Pretpostavljeno: kapacitet i potrosnja kombija, odrzavanje i fiksni troskovi.

## 24. 12. 2026: zapis rjesenja i pocetno rjesenje
- Zapis: lista ruta, svaka je par (tip vozila, redoslijed marketa).
- Zasto: odmah se vide vozilo i redoslijed, pa se lako mijenja i provjerava.
- Ogranicenja: razmatrano je kaznjavanje u funkciji cilja, ali tada treba birati
  velicinu kazne. Izabrano je odbacivanje nedopustenih promjena.
- Pocetno rjesenje: market se ubacuje tamo gdje najmanje povecava trosak.

## 24. 12. 2026: prvi algoritam, simulirano kaljenje
- Izabrano: simulirano kaljenje.
- Zasto: jednostavno je i moze izaci iz lokalnog minimuma, jer ponekad prihvata
  i losije rjesenje. Penjanje uz brdo to ne moze. Kod genetskog algoritma
  tesko je spojiti dva rjesenja, a da svaki market ostane posjecen tacno jednom.
- Male promjene: premjestanje marketa, zamjena dva marketa, zamjena krajeva
  dvije rute i promjena tipa vozila.
- Ogranicenja: nedopustena promjena se odbacuje.
- Parametri: temperatura od 100 do 1, 100000 ocjena. Na probnim podacima
  isprobane su i pocetne temperature 30 i 300 i krajnja 5. Na velikoj instanci
  su bile losije, a na maloj je razlika bila neznatna.

## 24. 12. 2026: drugi algoritam, tabu pretraga
- Izabrano: tabu pretraga.
- Zasto: koristi isti zapis i iste male promjene kao kaljenje, pa poredimo samo
  nacin pretrage. Zabrana sprecava vracanje na rute koje smo upravo napustili.
- Zabranjuje se ruta (tip vozila i redoslijed marketa) na 10 koraka,
  osim ako daje novo najbolje rjesenje.
- Ogranicenja: nedopustena promjena se odbacuje, kao i kod kaljenja.
- Posteno poredjenje: oba algoritma imaju 100000 ocjena.
- Sta nije radilo: sa 20 promjena po koraku tabu je na velikoj instanci bio znatno
  losiji. Na probnim podacima isprobano je 20, 50, 100, 200 i 400 promjena, pa je izabrano 100.

## 24. 12. 2026: poredjenje algoritama
- Razmatrano: jedno pokretanje ili vise pokretanja s razlicitim seedom.
- Izabrano: 20 pokretanja (seed 1 do 20), po 100000 ocjena za oba algoritma.
- Zasto: jedno pokretanje zavisi od srece. Sa 20 se vide prosjek i rasipanje,
  a cijelo poredjenje i dalje traje kratko, pa se lako ponovi.
- Nedopustivo rjesenje se broji kao neuspjeh.
- Mala: kaljenje prosjek 1919.09, najbolji 1873.16, najgori 1932.83.
  Tabu prosjek 1930.81, najbolji 1872.74, najgori 2007.62.
- Velika: kaljenje prosjek 12418.78, najbolji 11963.63, najgori 12814.47.
  Tabu prosjek 13024.65, najbolji 12755.55, najgori 13406.3.

## 25. 12. 2026: benchmark i poboljsanje malih promjena
- Prva verzija, 20 pokretanja, prosjek (kaljenje / tabu):
  mala 1910,09 / 1930,81 KM, velika 12418,78 / 13024,65 KM.
- Sta nije radilo: marketi su se premjestali na potpuno slucajna mjesta. Na benchmark
  instancama rjesenja su bila uglavnom losija od objavljenih.
- Izabrano: market se premjesta pored jednog od 15 najblizih marketa.
- Benchmark: C101, C208, R101, R208, RC108 (jedan tip vozila)
  i C101A, R101A, RC208A (heterogena flota, Liu i Shen, troskovi A).
- Zasto te instance: grupisani, razbacani i mijesani kupci, uski i siroki prozori.
- Druga verzija, 20 pokretanja, prosjek (kaljenje / tabu):
  mala 1917,21 / 1938,46 KM, velika 12126,66 / 12630,61 KM.
- Koliko je prosjek losiji od objavljenog, u procentima:

| Instanca | Kaljenje prije | Tabu prije | Kaljenje poslije | Tabu poslije |
|---|---|---|---|---|
| C101 | 38,7 | 52,9 | 0,0 | 7,9 |
| C208 | 31,9 | 44,4 | 2,6 | 3,8 |
| R101 | 6,8 | 15,3 | 2,4 | 4,6 |
| R208 | 27,6 | 33,7 | 10,7 | 13,0 |
| RC108 | 23,1 | 36,8 | 10,4 | 10,3 |
| C101A | 20,5 | 38,3 | 14,2 | 30,7 |
| R101A | 18,4 | 26,1 | 12,3 | 18,5 |
| RC208A | 11,7 | 18,9 | 7,0 | 7,5 |

- Provjera: objavljene rute za pet instanci kod nas daju isti trosak.
- Benchmark ima 10 pokretanja, jer ima vise instanci.

## 25. 12. 2026: zakljucak poredjenja
- Mala: algoritmi su podjednaki (kaljenje bolje 9, tabu 11 puta od 20).
- Velika: kaljenje je bolje 18 od 20 puta.
- Benchmark: kaljenje ima bolji prosjek na 7 od 8 instanci, na RC108 su skoro isti.
- Gdje zakazuje: heterogena flota s uskim prozorima (C101A, R101A), 12 do 31% losije.
- Moguci razlog: za drugaciji sastav flote treba promijeniti vise ruta odjednom,
  a nase male promjene mijenjaju najvise dvije.

## 25. 12. 2026: aplikacija i nova instanca
- Razmatrano: Streamlit i Flask s Leaflet mapom. Izabrano: Flask i Leaflet.
- Zasto: Flask koristi postojeci Python kod, a Leaflet podrzava klik na mapu.
- Automatsko postavljanje bira stvarne Bingo markete, a ne slucajne tacke.
- Najvise 80 marketa, da sve stane u jedan zahtjev prema OSRM servisu.

## 29. 12. 2026: izgled aplikacije
- Izmedju 15 prijedloga napravljenih uz AI izabran je "Autoput".
- Prva ugradnja nije bila kao prijedlog, pa je uradjena ponovo.
- Mapa prikazuje samo BiH, a dodana su i kretanje vozila i kasnjenja.

## 29. 12. 2026: izjava o AI
- Napisana IZJAVA_AI.md: alati, dijelovi za koje su koristeni i sta je odbaceno.

## 29. 12. 2026: README
- Napisan README.md s uputom za pokretanje i ponavljanje eksperimenata, uz pomoc AI alata (Claude).
- Dodan requirements.txt, da se biblioteke instaliraju jednom komandom.
- Skripte za podatke su opisane, ali ih ne treba ponovo pokretati, jer bi se podaci s OpenStreetMapa promijenili.

## 29. 12. 2026: dokumentacija podataka
- Napisan PODACI.md: izvori, datumi preuzimanja, provjera udaljenosti, pravila i format.
- Preuzeti podaci su odvojeni od pretpostavki, da se vidi sta je stvarno, a sta smo odredili sami.
- Obrisan postavi_dizajn.py, jer je sluzio samo za jednokratno postavljanje izgleda.

## 30. 12. 2026: aplikacija u browseru
- Razmatrano: samo pokretanje na racunaru ili i javni link.
- Izabrano: i javni link, preko GitHub Pages.
- Problem: GitHub Pages ne moze pokretati Python server.
- Rjesenje: isti Python kod radi u browseru, pomocu alata Pyodide. Algoritmi nisu mijenjani.

## 31. 12. 2026: dodatna analiza
- Pitanje: je li razlika algoritama slucajna i koliko rezultat zavisi od parametara.
- Uradjeno: permutacijski test i benchmark s drugim parametrima (analiza.py).
- Rezultat: kaljenje je pouzdano bolje na C101, R101, C101A i R101A. Na ostale cetiri razlika nije pouzdana.
- Tabu sa 400 promjena je u prosjeku bolji nego sa 100. Parametri nisu mijenjani, jer bi tada bili birani na istim pokretanjima na kojima se algoritmi porede.
