// Pokrece Python (Pyodide) u pozadini browsera i preko njega istu Flask aplikaciju.
import { loadPyodide } from "https://cdn.jsdelivr.net/npm/pyodide@314.0.8/pyodide.mjs";

async function pripremi() {
  const [python, paket] = await Promise.all([
    loadPyodide(),
    fetch("projekat.zip").then(odgovor => odgovor.arrayBuffer()),
  ]);
  python.unpackArchive(paket, "zip", { extractDir: "/projekat" });
  return python.runPython(`
import os, sys
os.chdir("/projekat")
sys.path.insert(0, "/projekat")
from aplikacija import app

def odgovori(adresa, tijelo):
    # Isto kao da je zahtjev stigao na 127.0.0.1:5000
    klijent = app.test_client()
    if tijelo == "":
        odgovor = klijent.get(adresa)
    else:
        odgovor = klijent.post(adresa, data=tijelo, content_type="application/json")
    return [odgovor.status_code, odgovor.get_data(as_text=True)]

odgovori
`);
}

const spremno = pripremi();
spremno.then(() => postMessage({ spremno: true }),
             greska => { console.error(greska); postMessage({ spremno: false }); });

onmessage = async ({ data: { broj, adresa, tijelo } }) => {
  try {
    const odgovori = await spremno;
    const rezultat = odgovori(adresa, tijelo);
    const [status, tekst] = rezultat.toJs();
    rezultat.destroy();
    postMessage({ broj, status, tekst });
  } catch (greska) {
    console.error(greska);
    postMessage({ broj, status: 500, tekst: JSON.stringify({
      greska: "Python se nije pokrenuo u browseru. Provjeri internet i osvježi stranicu." }) });
  }
};
