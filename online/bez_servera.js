// Samo za GitHub Pages: zahtjeve za server salje Pythonu u browseru.
// Ostatak stranice (skripta.js) ne zna za razliku.
{
  const radnik = new Worker("python_radnik.js", { type: "module" });
  const cekaju = {};
  let zadnji = 0;

  const obavijest = tekst => document.querySelectorAll(".poruka").forEach(p => { p.textContent = tekst; });
  document.addEventListener("DOMContentLoaded", () =>
    obavijest("Pokrećem Python u browseru. Prvi put to traje malo duže..."));

  radnik.onmessage = ({ data }) => {
    if ("spremno" in data) {
      if (data.spremno) obavijest("");
      return;
    }
    cekaju[data.broj](new Response(data.tekst, { status: data.status }));
    delete cekaju[data.broj];
  };
  radnik.onerror = () => obavijest("Python se nije pokrenuo. Provjeri internet i osvježi stranicu.");

  const obicni = window.fetch.bind(window);
  window.fetch = (adresa, opcije) => {
    if (!String(adresa).startsWith("/")) return obicni(adresa, opcije);
    return new Promise(rijesi => {
      cekaju[++zadnji] = rijesi;
      radnik.postMessage({ broj: zadnji, adresa, tijelo: opcije?.body ?? "" });
    });
  };
}
