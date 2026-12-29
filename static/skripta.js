const IMENA = { kaljenje: "Simulirano kaljenje", tabu: "Tabu pretraga" };
const VOZILA = { kombi: "Kombi", kamion: "Kamion", tegljac: "Tegljač", vozilo: "Vozilo" };
const BINGO_CENTAR = { naziv: "Distributivni centar Bingo", grad: "Tuzla",
  ulica: "Bosanska Poljana", broj: "bb", lat: 44.514447, lon: 18.584353 };
const GRUPE = { C: "Kupci su u grupama", R: "Kupci su nasumično raspoređeni",
  RC: "Dio kupaca je u grupama, a dio nasumično" };

let vrsta = "velika";    // mala, velika, nova ili provjera
let instanca = null;    // podaci o izabranoj instanci
let rezultati = {};     // rezultat svakog algoritma
let prikazan = null;    // algoritam cije se rute gledaju
let rute = [];          // te rute, s vremenima u koja je uracunato kasnjenje
let izabrana = null;    // broj izabranog vozila ili null za sva

let centar = null;      // centar nove instance
let marketi = [];       // marketi nove instance, s podacima koje je korisnik unio

let doba = 500;         // doba dana u minutama od ponoci (500 je 08:20)
let kasnjenje = 0;      // koliko minuta kasnije krecu sva vozila
let danTece = false;
let racuna = false;     // da li se rute upravo racunaju

let mapa = null;
let sloj = null;        // sve sto se na mapi mijenja: linije, marketi i vozila
let ikone = [];         // ikone[3] je ikona vozila 3 na mapi


// ---------- 1. POMOCNE FUNKCIJE ----------

const el = id => document.getElementById(id);
const imeVozila = tip => VOZILA[tip] || "Tip " + tip;
const BOJE = ["#ffcc00", "#ff6b35", "#5cc8ff", "#ff5fa2", "#b7f34d", "#ffffff",
  "#ffa94d", "#c9a6ff", "#4de0c0", "#ff8787", "#a5b4c4", "#e6d3a3"];
const boja = i => BOJE[i % BOJE.length];
const broj = (x, decimale = 0) => x.toLocaleString("de-DE", {
  minimumFractionDigits: decimale, maximumFractionDigits: decimale });

// Tekst iz podataka ne smije se protumaciti kao HTML
function cist(tekst) {
  const div = document.createElement("div");
  div.textContent = tekst;
  return div.innerHTML;
}

// Minute od ponoci pretvara u sate, a benchmark vrijeme ostavlja kao broj
function vrijeme(minute) {
  if (!instanca.geografska) return broj(minute, 1);
  const m = Math.round(minute);
  return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0");
}

// 75 pretvara u "1 h 15 min"
function trajanje(minute) {
  if (!instanca.geografska) return broj(minute, 1);
  const m = Math.round(minute);
  if (m < 60) return m + " min";
  return Math.floor(m / 60) + " h" + (m % 60 ? " " + m % 60 + " min" : "");
}

// "06:30" pretvara u 390, a prazno polje u null
function uMinute(tekst) {
  if (!tekst) return null;
  const [sati, minute] = tekst.split(":").map(Number);
  return 60 * sati + minute;
}

// Ime mjesta u kojem je market, a ako ga nema u podacima, ime najblizeg mjesta
function mjestoMarketa(m) {
  if (!instanca.geografska) return "Kupac " + m.broj;
  if (m.mjesto) return m.mjesto;
  const udaljenost = t => Math.hypot(t[1] - m.x, (t[2] - m.y) * .72);
  const najblize = MJESTA.reduce((a, b) => udaljenost(b) < udaljenost(a) ? b : a);
  m.mjesto = m.adresa.includes(", ") ? m.adresa.split(", ").pop() : najblize[0];
  return m.mjesto;
}

function kolicina(x) {
  if (!instanca.geografska) return "količina " + x;
  const cetiri = x % 10 >= 2 && x % 10 <= 4 && !(x % 100 >= 12 && x % 100 <= 14);
  return x + (cetiri ? " palete" : " paleta");
}

// Poruka se vidi i u obrascu za novu instancu i ispod kartica algoritama
function poruka(tekst, greska = false) {
  document.querySelectorAll(".poruka").forEach(p => {
    p.textContent = tekst;
    p.classList.toggle("greska", greska);
  });
}

async function zahtjev(adresa, podaci) {
  const opcije = podaci && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(podaci),
  };
  let odgovor;
  try {
    odgovor = await fetch(adresa, opcije);
  } catch (greska) {
    throw new Error("Aplikacija ne odgovara. Provjeri radi li još aplikacija.py u terminalu.");
  }
  const rezultat = await odgovor.json().catch(() => ({}));
  if (!odgovor.ok) throw new Error(rezultat.greska || "Došlo je do greške, pogledaj terminal.");
  return rezultat;
}

// Crtez vozila gleda udesno i ima boju svoje rute
function crtez(tip, b) {
  const tocak = x => `<circle cx="${x}" cy="26" r="4.5" fill="#222"/><circle cx="${x}" cy="26" r="1.8" fill="#ddd"/>`;
  const staklo = `fill="#dff3ff"`;
  const crtezi = {
    kombi: `<path class="tijelo" fill="${b}" d="M9 25V10q0-4 4-4h23q4 0 7 4l5 6 5 2q2 1 2 3v4z"/>
      <path ${staklo} d="M34 9h3q2 0 4 3l4 5H34zM24 9h7v8h-7z"/>${tocak(19)}${tocak(44)}`,
    kamion: `<path class="tijelo" fill="${b}" d="M3 4h36v20H3zM41 9h9q3 0 5 3l4 6v7H41z"/>
      <path class="crte" d="M10 4v20M17 4v20M24 4v20M31 4v20"/>
      <path ${staklo} d="M45 12h5q1.5 0 2.5 1.5l3 4.5H45z"/>${tocak(12)}${tocak(48)}`,
    tegljac: `<path class="tijelo" fill="${b}" d="M2 3h56v20H2zM60 7h9q3 0 4 3l3 7v8H60z"/>
      <path class="crte" d="M10 3v20M18 3v20M26 3v20M34 3v20M42 3v20M50 3v20"/>
      <path ${staklo} d="M64 10h5q1.5 0 2 1.5l2 5.5h-9z"/>${tocak(11)}${tocak(21)}${tocak(56)}${tocak(69)}`,
  };
  const sirina = tip === "tegljac" ? 80 : 62;
  return `<svg class="vozilo" viewBox="0 0 ${sirina} 32" width="${sirina}" height="32"
    aria-hidden="true">${crtezi[tip] || crtezi.kamion}</svg>`;
}


// ---------- 2. MAPA ----------

function napraviMapu(geografska) {
  if (mapa) mapa.stop().remove();
  if (geografska) {
    // Podloga je samo BiH iz karta.js, i ne moze se otici dalje od nje
    const okvir = L.latLngBounds(GRANICA);
    mapa = L.map("mapa", { zoomSnap: .1, zoomDelta: .6, maxZoom: 14, maxBounds: okvir.pad(.12),
      maxBoundsViscosity: 1, zoomControl: false, attributionControl: false });
    mapa.setMinZoom(mapa.getBoundsZoom(okvir, false, L.point(16, 16)));
    mapa.fitBounds(okvir, { padding: [16, 16], animate: false });
    // Klik izvan drzave ne radi nista, jer se slusa samo povrsina BiH
    L.polygon(GRANICA, { className: "bih" }).on("click", klikNaMapu).addTo(mapa);
    L.polyline(PUTEVI, { className: "put", interactive: false }).addTo(mapa);
    L.polyline(RIJEKE, { className: "rijeka", interactive: false }).addTo(mapa);
  } else {
    // Benchmark nema geografske koordinate, pa crtamo u obicnoj ravni
    mapa = L.map("mapa", { crs: L.CRS.Simple, minZoom: -2, zoomSnap: .1, zoomControl: false,
      attributionControl: false }).setView([50, 50], 2);
  }
  L.control.zoom({ position: "topright", zoomInTitle: "Približi", zoomOutTitle: "Udalji" }).addTo(mapa);
  mapa.on("zoomend", () => el("mapa").classList.toggle("blizu", mapa.getZoom() > 10.5));
  sloj = L.layerGroup().addTo(mapa);
}

function dodajOznaku(gdje, mjesto, klasa, html, visina = 0) {
  return L.marker(mjesto, { zIndexOffset: visina, interactive: klasa !== "grad", icon: L.divIcon({
    className: "", iconSize: [0, 0], html: `<div class="${klasa}">${html}</div>` }) }).addTo(gdje);
}

function dodajCentar(x, y) {
  dodajOznaku(sloj, [x, y], "centar", `<svg viewBox="0 0 32 28" width="32" height="28" aria-hidden="true">
    <path d="M2 11 16 2l14 9v15H2z"/><path fill="#fff" d="M8 15h16v11H8zM8 19h16M8 22.5h16"/></svg><b>${vrsta === "nova" || vrsta === "provjera" ? "Centar" : "Tuzla, centar"}</b>`, 700)
    .bindTooltip("Distributivni centar");
}

function priblizi(tacke) {
  if (!tacke.length) return;
  mapa.fitBounds(tacke, { padding: [45, 45], maxZoom: 13, animate: false });
  // Ako su marketi po cijeloj drzavi, prikazi cijelu BiH
  if (mapa.options.maxBounds && mapa.getZoom() < mapa.getMinZoom() + 1) {
    mapa.fitBounds(GRANICA, { padding: [16, 16], animate: false });
  }
}

// Uklapa mapu u okvir, a najmanje uvecanje je ono na kojem se vidi cijela BiH
function pribliziSve() {
  mapa.invalidateSize({ animate: false });
  if (instanca.geografska) mapa.setMinZoom(0).setMinZoom(mapa.getBoundsZoom(GRANICA, false, L.point(16, 16)));
  priblizi(instanca.mjesta.map(m => [m.x, m.y]));
}

function opisMarketa(i) {
  const m = instanca.mjesta[i];
  return `<b>${cist(mjestoMarketa(m))}</b><br>${instanca.geografska ? `${cist(m.naziv)}, market ${i}<br>` : ""}
    ${m.adresa ? cist(m.adresa) + "<br>" : ""}
    ${kolicina(m.palete)}, istovar ${trajanje(m.istovar)}<br>
    prima robu ${vrijeme(m.od)} do ${vrijeme(m.do)}<br>
    smiju doći: ${m.vozila.map(imeVozila).join(", ").toLowerCase()}`;
}

// Imena gradova, osim onih koje vec pise uz stanicu izabranog vozila
function dodajGradove(osim = []) {
  GRADOVI.filter(([ime]) => !osim.includes(ime) && (ime !== "Tuzla" || vrsta === "nova"))
    .forEach(([ime, x, y]) => dodajOznaku(sloj, [x, y], "grad", ime));
}

// Crta centar, markete, rute i vozila iz pocetka
function crtajMapu() {
  sloj.clearLayers();
  if (instanca.geografska) {
    const stanice = izabrana === null || !rute.length ? [] : rute[izabrana].stanice;
    dodajGradove(stanice.map(s => mjestoMarketa(instanca.mjesta[s.market])));
  }
  dodajCentar(instanca.mjesta[0].x, instanca.mjesta[0].y);
  if (!rute.length) {
    instanca.mjesta.forEach((m, i) => {
      if (i > 0) dodajOznaku(sloj, [m.x, m.y], "market", `<i></i><span>${i}</span>`).bindTooltip(opisMarketa(i));
    });
    ikone = [];
    return;
  }

  rute.forEach((ruta, r) => {
    const jeIzabrana = izabrana === r;
    const tiha = izabrana !== null && !jeIzabrana;
    const tacke = nadjiPut(ruta).tacke;
    if (jeIzabrana) L.polyline(tacke, { className: "obrub", interactive: false }).addTo(sloj);
    L.polyline(tacke, { color: ruta.boja, weight: jeIzabrana ? 6 : tiha ? 2.5 : 4, opacity: tiha ? .55 : .95 })
      .on("click", () => izaberi(r)).addTo(sloj);

    ruta.stanice.forEach((s, k) => {
      const m = instanca.mjesta[s.market];
      const klase = "market" + (jeIzabrana ? " izabran" : tiha ? " tih" : "") + (s.kasni ? " kasni" : "");
      dodajOznaku(sloj, [m.x, m.y], klase,
        `<i style="--boja:${ruta.boja}">${jeIzabrana ? k + 1 : ""}</i><span>${jeIzabrana && instanca.geografska ? cist(mjestoMarketa(m)) : s.market}</span>`, jeIzabrana ? 500 : 0)
        .bindTooltip(opisMarketa(s.market) + `<br><b>${ruta.ime} stiže u ${vrijeme(s.dolazak)}</b>`)
        .on("click", () => izaberi(r));
    });
  });

  ikone = !instanca.geografska ? [] : rute.map((ruta, r) =>
    dodajOznaku(sloj, [instanca.mjesta[0].x, instanca.mjesta[0].y],
      "na_putu" + (izabrana === r ? " izabran" : ""), crtez(ruta.tip, ruta.boja), izabrana === r ? 1200 : 900)
      .bindTooltip(ruta.ime).on("click", () => izaberi(r)));
  pomjeriVozila();
}


// ---------- 3. STVARNI PUTEVI ----------
// Put jedne rute: tacke linije, predjeni dio puta do svake tacke (od 0 do 1)
// i predjeni dio puta do svake stanice (od 0 do 1)

// Jednom preuzeti putevi ostaju zapamceni u browseru, da se server ne pita ponovo
const putevi = JSON.parse(localStorage.getItem("putevi") || "{}");

function zbirovi(duzine) {
  let zbir = 0;
  const redom = [0, ...duzine.map(d => zbir += d)];
  return redom.map(x => x / (zbir || 1));
}

function napraviPut(tacke, stanice) {
  // Stepen duzine je u BiH kraci od stepena sirine, otuda 0.72
  const duzine = tacke.slice(1).map((t, i) => Math.hypot(t[0] - tacke[i][0], (t[1] - tacke[i][1]) * .72));
  const dijelovi = zbirovi(duzine);
  return { tacke, dijelovi, stanice: stanice || dijelovi };
}

function mjestaRute(ruta) {
  const redoslijed = [0, ...ruta.stanice.map(s => s.market), 0];
  return redoslijed.map(i => [instanca.mjesta[i].x, instanca.mjesta[i].y]);
}

const kljucPuta = ruta => mjestaRute(ruta).map(t => t[1] + "," + t[0]).join(";");

// Dok stvarni put ne stigne sa servera, ruta je nacrtana ravnim linijama
const nadjiPut = ruta => putevi[kljucPuta(ruta)] || napraviPut(mjestaRute(ruta));

// Puteve trazi jedan po jedan, s pauzom, da ne optereti besplatni server
async function preuzmiPuteve() {
  if (!instanca.geografska) return;
  const ove = rezultati[prikazan];
  for (let r = 0; r < ove.rute.length; r++) {
    const kljuc = kljucPuta(ove.rute[r]);
    if (putevi[kljuc]) continue;
    el("stanje_puteva").textContent = `Učitavam stvarne puteve: ${r + 1} od ${ove.rute.length}`;
    try {
      const odgovor = await fetch("https://router.project-osrm.org/route/v1/driving/" + kljuc
        + "?overview=simplified&geometries=geojson");
      const put = (await odgovor.json()).routes[0];
      putevi[kljuc] = napraviPut(put.geometry.coordinates.map(t => [t[1], t[0]]),
        zbirovi(put.legs.map(dio => dio.distance)));
      try { localStorage.setItem("putevi", JSON.stringify(putevi)); } catch { /* nema vise mjesta */ }
    } catch (greska) {
      if (rezultati[prikazan] === ove) {
        el("stanje_puteva").textContent = "Servis za puteve ne odgovara, pa su neke rute nacrtane ravnim linijama.";
      }
      return;
    }
    if (rezultati[prikazan] !== ove) return;  // korisnik je u medjuvremenu presao na nesto drugo
    crtajMapu();
    await new Promise(nastavi => setTimeout(nastavi, 1000));
    if (rezultati[prikazan] !== ove) return;
  }
  el("stanje_puteva").textContent = "";
}


// ---------- 4. VRIJEME, KASNJENJE I KRETANJE VOZILA ----------

// Ponovo racuna raspored ako sva vozila krenu kasnije za "kasnjenje" minuta
function dodajKasnjenje(ruta, r) {
  let sada = ruta.polazak + kasnjenje;
  let staroVrijeme = ruta.polazak;
  const polazak = sada;
  const stanice = ruta.stanice.map(s => {
    const m = instanca.mjesta[s.market];
    const dolazak = sada + (s.dolazak - staroVrijeme);  // voznja traje isto
    const pocetak = Math.max(dolazak, m.od);            // ako stigne ranije, ceka
    sada = pocetak + m.istovar;
    staroVrijeme = s.pocetak + m.istovar;
    const kasni = pocetak - m.do;
    return { market: s.market, dolazak, pocetak, kraj: sada, kasni: kasni > .5 ? kasni : 0 };
  });
  return { ...ruta, stanice, polazak, povratak: sada + (ruta.povratak - staroVrijeme),
    boja: boja(r), ime: imeVozila(ruta.tip) + " " + (r + 1) };
}

// Gdje je vozilo u ovo doba dana i sta radi
function polozaj(ruta) {
  const kuci = { mjesto: [instanca.mjesta[0].x, instanca.mjesta[0].y], uCentru: true };
  if (doba < ruta.polazak) return { ...kuci, opis: "polazi u " + vrijeme(ruta.polazak) };
  if (doba >= ruta.povratak) return { ...kuci, opis: "vratio se u " + vrijeme(ruta.povratak) };

  let krenuo = ruta.polazak;
  for (let k = 0; k <= ruta.stanice.length; k++) {
    const s = ruta.stanice[k];  // na kraju nema vise stanica, vraca se u centar
    const stize = s ? s.dolazak : ruta.povratak;
    if (doba < stize) {
      return { ...tackaNaPutu(nadjiPut(ruta), k, (doba - krenuo) / (stize - krenuo)),
        opis: s ? "vozi: " + mjestoMarketa(instanca.mjesta[s.market]) : vrsta === "nova" ? "vraća se u centar" : "vraća se u Tuzlu" };
    }
    if (doba < s.kraj) {
      const m = instanca.mjesta[s.market];
      return { mjesto: [m.x, m.y], opis: (doba < s.pocetak ? "čeka: " : "istovara: ") + mjestoMarketa(m) };
    }
    krenuo = s.kraj;
  }
}

// Tacka na putu izmedju stanice k i sljedece, npr. dio = 0.5 je na pola puta
function tackaNaPutu(put, k, dio) {
  const cilj = put.stanice[k] + dio * (put.stanice[k + 1] - put.stanice[k]);
  let i = put.dijelovi.findIndex(d => d >= cilj);
  if (i < 1) i = 1;
  const [a, b] = [put.tacke[i - 1], put.tacke[i]];
  const f = (cilj - put.dijelovi[i - 1]) / (put.dijelovi[i] - put.dijelovi[i - 1] || 1);
  return { mjesto: [a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])], lijevo: b[1] < a[1] };
}

function pomjeriVozila() {
  if (!instanca || !instanca.geografska) return;
  el("sat").textContent = vrijeme(doba);
  el("doba_dana").value = doba;
  ikone.forEach((ikona, r) => {
    const p = polozaj(rute[r]);
    ikona.setLatLng(p.mjesto);
    const crtezVozila = ikona.getElement().firstChild;
    crtezVozila.classList.toggle("u_centru", Boolean(p.uCentru));
    if (p.lijevo !== undefined) crtezVozila.classList.toggle("lijevo", p.lijevo);
    el("radi" + r).textContent = p.opis;
  });
}

function pokreniDan(tece) {
  danTece = tece;
  el("igra").textContent = tece ? "Pauza" : "Pokreni dan";
  if (tece && instanca && doba >= instanca.mjesta[0].do) doba = instanca.mjesta[0].od;
}

setInterval(() => {  // 25 puta u sekundi pomjeri sat za pola minute
  if (!danTece || !rute.length) return;
  doba += .5;
  if (doba >= instanca.mjesta[0].do) pokreniDan(false);
  pomjeriVozila();
}, 40);


// ---------- 5. PRIKAZ REZULTATA ----------

// Koji dijelovi stranice se vide: obrazac za novu instancu ili rezultati
function prikaziDijelove() {
  const obrazac = vrsta === "nova" && !prikazan && !racuna;
  el("dio_nova").hidden = el("dio_marketi").hidden = !obrazac;
  el("dio_provjera").hidden = vrsta !== "provjera";
  el("dio_algoritmi").hidden = obrazac;
  el("dio_vozila").hidden = el("raspored").hidden = !prikazan;
  el("dio_kasnjenje").hidden = el("cesta").hidden = !prikazan || !instanca.geografska;
  el("mapa").classList.toggle("postavljanje", obrazac);
}

function sakrijRezultate() {
  rezultati = {};
  prikazan = null;
  rute = [];
  ikone = [];
  izabrana = null;
  kasnjenje = 0;
  el("kasnjenje").value = 0;
  el("stanje_puteva").textContent = "";
  el("poredjenje").innerHTML = "";
  poruka("");
  prikaziDijelove();
  prikaziKartice();
  prikaziBrojke();
}

function prikaziBrojke() {
  const geografska = !instanca || instanca.geografska;
  const rezultat = rezultati[prikazan];
  const palete = instanca && instanca.mjesta.reduce((zbir, m) => zbir + m.palete, 0);
  const kasne = rute.flatMap(r => r.stanice).filter(s => s.kasni).length;
  const brojke = [
    [geografska ? "Trošak dana" : "Trošak", rezultat ? broj(rezultat.trosak) + (geografska ? " KM" : "") : "–"],
    ["Vozila na putu", rezultat ? rute.length : "–"],
    [geografska ? "Kilometara" : "Dužina puta", rezultat ? broj(rezultat.km) : "–"],
    [geografska ? "Paleta" : "Količina", instanca ? broj(palete) : "–"],
  ];
  el("brojke").innerHTML = brojke.map(([naziv, x]) => `<div><dt>${naziv}</dt><dd>${x}</dd></div>`).join("")
    + `<div class="${kasne ? "kasni" : "tacno"}"><dt>Kasne dostave</dt><dd>${rezultat ? kasne : "–"}</dd></div>`;
}

// Dvije kartice, za svaki algoritam jedna
function prikaziKartice() {
  const imena = Object.keys(IMENA);
  const dobri = imena.filter(a => rezultati[a] && !rezultati[a].greske.length).map(a => rezultati[a].trosak);
  const najmanji = Math.min(...dobri);
  const jedinica = instanca && instanca.geografska ? " KM" : "";
  el("algoritmi").innerHTML = imena.map(a => {
    const r = rezultati[a];
    let cijena = "–", opis = racuna ? "računam..." : "";
    if (r && r.greske.length) {
      [cijena, opis] = ["neuspjeh", "nema dovoljno vozila ili vremena"];
    } else if (r) {
      const razlika = r.trosak - najmanji;
      cijena = broj(r.trosak) + jedinica;
      opis = razlika > .005 ? "skuplje za " + broj(razlika, razlika < 10 ? 2 : 0) + jedinica
        : dobri.length === 2 && dobri[0] === dobri[1] ? "isti trošak" : "jeftinije rješenje";
      if (instanca.objavljeno) opis = broj(100 * (r.trosak / instanca.objavljeno - 1), 1) + " % lošije od objavljenog";
    }
    return `<button data-algoritam="${a}" aria-pressed="${a === prikazan}" ${prikazan ? "" : "disabled"}>
      <span>${IMENA[a]}</span><b>${cijena}</b><small>${opis}</small></button>`;
  }).join("");
  el("algoritmi").querySelectorAll("button").forEach(dugme => {
    dugme.onclick = () => prikaziAlgoritam(dugme.dataset.algoritam);
  });
}

// Sve neposjecene markete pise u jednom redu, a ostale greske jednu ispod druge
function opisiGreske(greske) {
  const neposjecen = /^Market (\d+) je posjecen 0 puta$/;
  const bezDostave = greske.filter(g => neposjecen.test(g)).map(g => g.match(neposjecen)[1]);
  const redovi = greske.filter(g => !neposjecen.test(g));
  if (bezDostave.length) redovi.unshift("Bez dostave ostaju marketi: " + bezDostave.join(", "));
  return redovi.map(cist).join("<br>");
}

function prikaziPoredjenje() {
  const imena = Object.keys(IMENA).filter(a => rezultati[a]);

  const red = (naslov, vrijednost) => `<tr><th>${naslov}</th>${imena.map(a =>
    `<td>${vrijednost(rezultati[a])}</td>`).join("")}</tr>`;

  let html = `<tr><th></th>${imena.map(a => `<th>${IMENA[a]}</th>`).join("")}</tr>`;
  html += red("Trošak", r => r.greske.length ? "<b>neuspjeh</b>"
    : `<b>${broj(r.trosak, 2)}${instanca.geografska ? " KM" : ""}</b>`);
  html += red("Ograničenja", r => r.greske.length ? "nisu zadovoljena" : "zadovoljena");
  if (instanca.objavljeno) {
    html += red("Lošije od objavljenog", r => r.greske.length ? "nema"
      : broj(100 * (r.trosak / instanca.objavljeno - 1), 1) + " %");
  }
  for (const tip in instanca.vozila) {
    html += red(imeVozila(tip), r => r.vozila[tip] + " od " + instanca.vozila[tip].broj);
  }
  html += red(instanca.geografska ? "Kilometara" : "Dužina puta", r => broj(r.km, 1));
  html += red("Računanje", r => broj(r.sekunde, 1) + " s");

  el("poredjenje").innerHTML = html;
}

function prikaziVozila() {
  el("vozila").innerHTML = rute.map((ruta, r) => {
    const kasne = ruta.stanice.filter(s => s.kasni).length;
    return `<li><button data-vozilo="${r}" aria-pressed="${izabrana === r}" style="--boja:${ruta.boja}">
      ${crtez(ruta.tip, ruta.boja)}
      <span class="ime"><b>${ruta.ime}</b><small id="radi${r}"></small></span>
      ${kasne ? `<em>kasni ${kasne}</em>` : ""}
      <span class="teret"><span class="mjera"><i style="width:${100 * ruta.teret / ruta.kapacitet}%"></i></span>
        <small>${ruta.teret} od ${instanca.geografska ? kolicina(ruta.kapacitet) : ruta.kapacitet}</small></span></button></li>`;
  }).join("");
  el("vozila").querySelectorAll("button").forEach(dugme => {
    dugme.onclick = () => izaberi(Number(dugme.dataset.vozilo));
  });
}

function stanjeDostave(s) {
  const m = instanca.mjesta[s.market];
  if (s.kasni) return "kasni " + trajanje(s.kasni);
  if (s.pocetak - s.dolazak > 1) return "stiže ranije, čeka " + trajanje(s.pocetak - s.dolazak);
  return "na vrijeme, rezerva " + trajanje(m.do - s.pocetak);
}

function prikaziRaspored() {
  const greske = rezultati[prikazan].greske;
  let html = greske.length ? `<p class="greska">Ovo nije potpuno rješenje.<br>${opisiGreske(greske)}</p>` : "";
  const ruta = rute[izabrana];
  if (!ruta) {
    html += `<h2>Sva vozila</h2><p>Izaberi vozilo u listi ili na mapi da vidiš njegov raspored.</p>`;
  } else {
    const cijena = instanca.vozila[ruta.tip];
    const trosak = cijena.fiksni + cijena.po_km * ruta.km;
    html += `<h2>${crtez(ruta.tip, ruta.boja)}<span>${ruta.ime}</span><button id="sva">Prikaži sva</button></h2>
      <p class="sazetak">${instanca.geografska ? `${broj(ruta.km)} km, ${broj(trosak, 2)} KM, na putu ${trajanje(ruta.povratak - ruta.polazak)}`
        : `Dužina puta ${broj(ruta.km, 1)}`}</p>
      <ol style="--boja:${ruta.boja}">
        <li><time>${vrijeme(ruta.polazak)}</time><div><b>Polazak iz centra</b></div></li>
        ${ruta.stanice.map(s => {
          const m = instanca.mjesta[s.market];
          return `<li class="${s.kasni ? "kasni" : ""}"><time>${vrijeme(s.dolazak)}</time><div><b>${cist(mjestoMarketa(m))}</b>
            <span>${kolicina(m.palete)}, prima ${vrijeme(m.od)} do ${vrijeme(m.do)}</span>
            <span class="stanje">${stanjeDostave(s)}</span></div></li>`;
        }).join("")}
        <li><time>${vrijeme(ruta.povratak)}</time><div><b>Povratak u centar</b></div></li>
      </ol>`;
  }
  el("raspored").innerHTML = html;
  if (ruta) el("sva").onclick = () => izaberi(izabrana);
}

function prikaziKasnjenje() {
  const kasne = rute.flatMap(r => r.stanice).filter(s => s.kasni).sort((a, b) => b.kasni - a.kasni);
  const poslije = rute.filter(r => r.povratak > instanca.mjesta[0].do + .5).length;
  let tekst = "Sve dostave stižu na vrijeme.";
  if (kasne.length) {
    tekst = "Kasni: " + kasne.slice(0, 5).map(s =>
      mjestoMarketa(instanca.mjesta[s.market]) + " " + trajanje(s.kasni)).join(", ")
      + (kasne.length > 5 ? ` i još ${kasne.length - 5}.` : ".");
  }
  if (poslije) tekst += ` Poslije ${vrijeme(instanca.mjesta[0].do)} vraća se vozila: ${poslije}.`;
  el("koliko_kasni").textContent = kasnjenje ? trajanje(kasnjenje) : "na vrijeme";
  el("ko_kasni").textContent = tekst;
}

function osvjezi() {
  rute = rezultati[prikazan].rute.map(dodajKasnjenje);
  prikaziBrojke();
  prikaziVozila();
  prikaziRaspored();
  prikaziKasnjenje();
  crtajMapu();
}

function izaberi(r) {
  izabrana = izabrana === r ? null : r;  // drugi klik na isto vozilo vraca sva
  prikaziRaspored();
  crtajMapu();
  el("vozila").querySelectorAll("button").forEach((dugme, i) => {
    dugme.setAttribute("aria-pressed", i === izabrana);
  });
  if (izabrana !== null) {
    el("raspored").scrollTop = 0;
    el("vozila").children[izabrana].scrollIntoView({ block: "nearest" });
  }
}

function prikaziAlgoritam(algoritam) {
  prikazan = algoritam;
  izabrana = rezultati[algoritam].rute.length ? 0 : null;  // odmah se vidi raspored prvog vozila
  prikaziDijelove();
  prikaziKartice();
  el("doba_dana").min = instanca.mjesta[0].od;
  el("doba_dana").max = instanca.mjesta[0].do;
  prikaziPoredjenje();
  osvjezi();
  preuzmiPuteve();
}


// ---------- 6. NOVA INSTANCA ----------

function izaberiKlik(sta) {
  document.querySelector(`[name=klik][value=${sta}]`).checked = true;
}

function klikNaMapu(dogadjaj) {
  if (vrsta !== "nova" || prikazan || racuna) return;
  const mjesto = { naziv: "Tačka s mape", lat: dogadjaj.latlng.lat, lon: dogadjaj.latlng.lng };
  if (document.querySelector("[name=klik]:checked").value === "centar") {
    centar = mjesto;
    izaberiKlik("market");
  } else {
    marketi.push(mjesto);
  }
  prikaziNovu();
}

async function postaviMarkete() {
  el("postavi").disabled = true;
  try {
    const trazeno = Number(el("broj").value);
    const mjesto = centar || BINGO_CENTAR;
    const izabrani = await zahtjev("/postavi", {
      centar: mjesto, broj: el("broj").value, krug: el("krug").value, seed: el("seed").value });
    centar = mjesto;
    marketi = izabrani;
    izaberiKlik("market");
    prikaziNovu();
    priblizi([centar, ...marketi].map(m => [m.lat, m.lon]));
    if (izabrani.length < trazeno) {
      poruka(`U tom krugu ima samo ${izabrani.length} Bingo marketa. Povećaj krug ako želiš više.`);
    }
  } catch (greska) {
    poruka(greska.message, true);
  }
  el("postavi").disabled = false;
}

// Crta novu instancu dok je korisnik jos pravi, stari rezultati vise ne vaze
function prikaziNovu() {
  instanca = null;
  sakrijRezultate();
  sloj.clearLayers();
  dodajGradove();
  if (centar) dodajCentar(centar.lat, centar.lon);
  marketi.forEach((m, i) => {
    dodajOznaku(sloj, [m.lat, m.lon], "market", `<i></i><span>${i + 1}</span>`)
      .bindTooltip(`<b>${i + 1}. ${cist(m.naziv)}</b>`);
  });
  el("naslov_marketa").textContent = `Marketi (${marketi.length})`;
  el("marketi").replaceChildren(...marketi.map(redMarketa));
}

function redMarketa(market, i) {
  const okvir = document.createElement("details");
  const adresa = [market.ulica, market.broj].filter(Boolean).join(" ");
  okvir.innerHTML = `
    <summary>${i + 1}. ${cist(market.naziv)}
      <small>${cist([adresa, market.grad].filter(Boolean).join(", "))}</small></summary>
    <div class="polja">
      <label>Paleta <input data-polje="palete" type="number" min="1" placeholder="slučajno"></label>
      <label>Istovar (min) <input data-polje="istovar" type="number" min="1" placeholder="slučajno"></label>
      <label>Prima robu od <input data-polje="od" type="time"></label>
      <label>Prima robu do <input data-polje="do" type="time"></label>
      <label>Smiju doći
        <select data-polje="vozila">
          <option value="">slučajno</option>
          <option value="kombi">samo kombi</option>
          <option value="kombi kamion">kombi i kamion</option>
          <option value="kombi kamion tegljac">sva vozila</option>
        </select></label>
      <button class="okvir">Ukloni</button>
    </div>`;
  okvir.querySelectorAll("[data-polje]").forEach(polje => {
    polje.value = market[polje.dataset.polje] || "";
    polje.onchange = () => { market[polje.dataset.polje] = polje.value; };
  });
  okvir.querySelector("button").onclick = () => {
    marketi.splice(i, 1);
    prikaziNovu();
  };
  return okvir;
}

function procitajVozila() {
  const vozila = {};
  document.querySelectorAll("#vozila_nova input").forEach(polje => {
    const { tip, polje: naziv } = polje.dataset;
    vozila[tip] = { ...vozila[tip], [naziv]: polje.value };
  });
  return vozila;
}

async function napraviNovu() {
  instanca = await zahtjev("/nova", {
    centar,
    marketi: marketi.map(m => ({ ...m, od: uMinute(m.od), do: uMinute(m.do) })),
    vozila: procitajVozila(),
    seed: el("seed").value,
  });
}


// ---------- 7. RACUNANJE I DOGADJAJI ----------

// Npr. RC108: RC su grupa, a prva cifra govori jesu li prozori uski ili siroki
function opisiZadatak() {
  const [, grupa, cifra] = instanca.naziv.match(/^([A-Z]+)(\d)/);
  el("opis").textContent = `${GRUPE[grupa]}, ${cifra === "1" ? "uski" : "široki"} vremenski prozori`
    + `${instanca.naziv.endsWith("A") ? ", različiti tipovi vozila" : ""}. Najbolje objavljeno rješenje: ${broj(instanca.objavljeno, 2)}.`;
}

// Zove se kad se izabere instanca. Vlastite i benchmark instance odmah racuna.
async function promijeniInstancu() {
  document.querySelectorAll("[data-vrsta]").forEach(dugme => {
    dugme.setAttribute("aria-pressed", dugme.dataset.vrsta === vrsta);
  });
  instanca = null;
  sakrijRezultate();
  if (vrsta === "nova") {
    napraviMapu(true);
    prikaziNovu();
    priblizi([centar, ...marketi].filter(Boolean).map(m => [m.lat, m.lon]));
    return;
  }
  try {
    instanca = await zahtjev("/instanca/" + (vrsta === "provjera" ? el("benchmark").value : vrsta));
    instanca.mjesta.forEach((m, i) => { m.broj = i; });
    napraviMapu(instanca.geografska);
    if (vrsta === "provjera") opisiZadatak();
    await izracunaj();
  } catch (greska) {
    poruka(greska.message, true);
  }
}

// Racuna oba algoritma i prikazuje bolje rjesenje
async function izracunaj() {
  sakrijRezultate();
  racuna = true;
  zakljucaj(true);
  prikaziDijelove();
  prikaziKartice();
  try {
    if (vrsta === "nova") {
      poruka("Preuzimam udaljenosti i vremena vožnje...");
      await napraviNovu();
      instanca.mjesta.forEach((m, i) => { m.broj = i; });
      poruka("");
    }
    crtajMapu();
    pribliziSve();
    prikaziBrojke();
    const podaci = { instanca: instanca.naziv };
    for (const polje of ["seed", "broj_ocjena", "t_pocetna", "t_krajnja", "broj_susjeda", "trajanje"]) {
      podaci[polje] = el(polje).value;
    }
    const novi = {};
    for (const algoritam in IMENA) {
      novi[algoritam] = await zahtjev("/rijesi", { ...podaci, algoritam });
    }
    rezultati = novi;
  } catch (greska) {
    racuna = false;
    if (vrsta === "nova") prikaziNovu();
    prikaziKartice();
    poruka(greska.message, true);
  }
  racuna = false;
  zakljucaj(false);
  if (!rezultati.tabu) return;
  // Bolje je rjesenje s manje gresaka, pa s manjim troskom
  const { kaljenje, tabu } = rezultati;
  const razlika = kaljenje.greske.length - tabu.greske.length || kaljenje.trosak - tabu.trosak;
  prikaziAlgoritam(razlika < 0 ? "kaljenje" : "tabu");
  pribliziSve();
}

// Dok se racuna, ne moze se preci na drugu instancu
function zakljucaj(da) {
  document.querySelectorAll("[data-vrsta], #benchmark, #ponovo").forEach(e => { e.disabled = da; });
}

document.querySelectorAll("[data-vrsta]").forEach(dugme => {
  dugme.onclick = () => { vrsta = dugme.dataset.vrsta; promijeniInstancu(); scrollTo(0, 0); };
});
el("benchmark").onchange = promijeniInstancu;
el("izracunaj").onclick = izracunaj;
el("otvori_postavke").onclick = () => el("postavke").showModal();
el("zatvori").onclick = () => el("postavke").close();
el("ponovo").onclick = () => {
  el("postavke").close();
  if (vrsta !== "nova" || prikazan) izracunaj();
};
el("postavi").onclick = postaviMarkete;
el("obrisi").onclick = () => { centar = null; marketi = []; izaberiKlik("centar"); prikaziNovu(); };
el("igra").onclick = () => pokreniDan(!danTece);
el("doba_dana").oninput = () => { pokreniDan(false); doba = Number(el("doba_dana").value); pomjeriVozila(); };
el("kasnjenje").oninput = () => { kasnjenje = Number(el("kasnjenje").value); osvjezi(); };
window.onerror = tekst => poruka("Greška na stranici: " + tekst, true);
pokreniDan(!matchMedia("(prefers-reduced-motion: reduce)").matches);
promijeniInstancu();
