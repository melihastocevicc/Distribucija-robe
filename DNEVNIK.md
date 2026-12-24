# Dnevnik odluka

## 23. 12. 2026: izbor jezika i priprema
- Razmatrano: Python, VS Code i Git
- Izabrano: Python, VS Code i Git.
- Šta nije radilo: PowerShell je blokirao aktiviranje .venv, pa koristim
  Command Prompt. Stari folder je bio vezan za obrisani GitHub repozitorij,
  pa sam počela u novom folderu.

## 24. 12. 2026: izvor lokacija
- Razmatrano: Overpass server i gotova datoteka za BiH s Geofabrika.
  Oba koriste OpenStreetMap podatke.
- Izabrano: Overpass. Preuzeto je 1156 supermarketa.
- Zašto: podaci su stvarni i javno dostupni, a skripta ih preuzima
  direktno. Snimljeni su, pa server više ne treba.
- Šta nije radilo: server je prvo vraćao grešku 502. Skripta je zato
  dobila ponavljanje pokušaja i rezervni server.

## 24. 12. 2026: izbor lanca
- Razmatrano: Bingo i Konzum
- Izabrano: Bingo, 129 marketa.
- Zašto: ima ih dovoljno za obje instance.
- Šta nije radilo: većini marketa na mapi fali adresa (100 je bez grada,
  96 bez ulice). Polja su ostala prazna, koristim koordinate.

## 24. 12. 2026: dupli marketi
- Razmatrano: zadržati sve markete ili izostaviti one koji su preblizu.
- Izabrano: unutar 200 m ostaje samo jedan Bingo.
- Zašto: isti market je nekad ucrtan dvaput. Bolje je izostaviti jedan
  stvarni market nego zadržati jedan koji ne postoji.
- Rezultat: nađeno 10 bliskih parova. Prije čišćenja 129 marketa,
  poslije 120.
- Mana: moguće je da je izostavljena i neka stvarna prodavnica.
## 24. 12. 2026: distributivni centar
- Razmatrano: Bingo centar u Tuzli i Bingo centar u Sarajevu.
- Izabrano: Tuzla, Bosanska Poljana bb.
- Zasto: tu je sjediste Binga, a osnovni model trazi jedan centar.
- Izvor: adresa iz medijskih objava (Klix, eKapija), a koordinate ocitane s Google Maps,
  oznaka "Bingo HQ and LC".

## 24. 12. 2026: mala i velika instanca
- Razmatrano: slucajan izbor marketa ili marketi najblizi centru za malu instancu.
- Izabrano: mala ima 25 najblizih marketa, velika ima svih 120 ociscenih marketa.
- Zasto: mala predstavlja lokalnu dostavu, a velika dostavu po cijeloj BiH.
  Izbor po udaljenosti uvijek daje iste markete, pa se moze ponoviti.
- Napomena: vazdusna udaljenost koristi se samo za ovaj izbor, a ne za rute.

## 24. 12. 2026: udaljenosti i vremena voznje
- Izabrano: OSRM, jer racuna po stvarnim putevima iz OpenStreetMapa.
- Zasto: besplatan je i vraca i udaljenost i vrijeme, posebno za svaki smjer.
- Kako: 121 lokacija podijeljena je u grupe po 40, pa se salje 16 manjih zahtjeva.
  Svaki dio se odmah snima, pa se nakon prekida nastavlja gdje se stalo.
- Nedostatak: OSRM racuna vrijeme za automobil, pa za teretna vozila treba korekcija.