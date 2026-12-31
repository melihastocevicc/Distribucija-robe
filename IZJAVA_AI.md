# Izjava o upotrebi alata vještačke inteligencije

## Korišteni alati

| Alat | Za šta |
|---|---|
| Claude Code (Anthropic) | plan rada, kod, objašnjenja, izgled aplikacije i tekstovi |
| Impeccable | pravila za dizajn i provjera izgleda; koristio ga je Claude |

## Za koje dijelove

| Dio | Kako je korišten AI |
|---|---|
| Skripte za podatke | napisao ih je Claude, ja sam ih pokretala i provjeravala ispis |
| Pravila za količine, prozore, pristup i vozila | predložio ih je Claude, ja sam ih prihvatila |
| Model i algoritmi | kod je napisao Claude, uz objašnjenje |
| Benchmark i eksperimenti | skripte je napisao Claude, a rezultati u projektu su dobijeni pokretanjem na mom računaru |
| Aplikacija i dizajn | kod je napisao Claude, a izgled sam birala i tražila izmjene |
| README, dokumentacija podataka, dnevnik i ova izjava | tekst je pripremio Claude prema toku rada, ja sam ga pregledala |

Lokacije i udaljenosti nije napravio AI. Preuzete su iz javnih izvora navedenih u
`PODACI.md`.

| Seminarski rad | tekst je pripremio Claude na osnovu mojih podataka i rezultata, ja sam ga pregledala i ispravila |


## Šta sam uradila sama

- Izabrala sam da projekat koristi samo Bingo markete.
- Pokretala sam sve skripte i eksperimente na svom računaru.
- Na Google Maps sam pronašla koordinate distributivnog centra i otvorila pet ruta za
  provjeru udaljenosti.
- Izabrala sam izgled aplikacije između 15 prijedloga.

## Šta je promijenjeno ili odbačeno i zašto

| Prijedlog | Šta je urađeno | Zašto |
|---|---|---|
| Preuzimanje cijele Geofabrik datoteke za BiH | odbačeno | Overpass servis je proradio, pa nije bila potrebna |
| Prva verzija algoritama, u kojoj se market premješta na potpuno slučajno mjesto | promijenjeno: premješta se pored jednog od 15 najbližih | na benchmark instancama rezultati su bili 7 do 53% lošiji od objavljenih |
| Tabu pretraga sa 20 promjena po koraku | promijenjeno na 100 | na velikoj instanci je bila znatno lošija |
| Prvi izgled aplikacije | odbačen | nije mi se sviđao, imao je premalo boja i sadržaja, a mapa je prikazivala i okolne zemlje |
| Prva ugradnja izabranog izgleda | urađena ponovo | raspored nije bio kao na izabranom prijedlogu |
| Crna traka s menijem na vrhu stranice | uklonjena | nisam je željela, pa su linkovi premješteni na dno |

## Provjera

- Program za svako rješenje provjerava sva ograničenja.
- Objavljene rute za pet benchmark instanci u mom programu daju objavljeni trošak.
- Udaljenosti su upoređene s vazdušnim i s pet ruta na Google Maps.

| Verzija aplikacije u browseru | kod je napisao Claude |

| Seminarski rad - tekst je djelimično pripremio Claude na osnovu podataka i rezultata iz projekta, ja sam ih pregledala |