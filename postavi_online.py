# Priprema aplikaciju da radi direktno u browseru, preko GitHub Pages.
# Stavi ovaj fajl pored aplikacija.py i pokreni: python postavi_online.py
# Ne mijenja nijedan postojeci Python fajl. Poslije ga obrisi.
import base64
import io
import os
import re
import shutil
import subprocess
import sys
import zipfile

os.chdir(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists("aplikacija.py"):
    sys.exit("GRESKA: ovaj fajl mora biti u istom folderu gdje je aplikacija.py")

PAKET = """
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
"""

print("1. Dodajem fajlove")
with zipfile.ZipFile(io.BytesIO(base64.b64decode(PAKET))) as arhiva:
    arhiva.extractall(".")
    for ime in arhiva.namelist():
        print("  dodano:", ime)

if not os.path.exists("requirements.txt"):
    with open("requirements.txt", "w", encoding="utf-8") as f:
        f.write("flask\nrequests\n")

# Ovo dvoje ne ide na GitHub: probna instanca i napravljena stranica
with open(".gitignore", encoding="utf-8-sig") as f:
    redovi = f.read().splitlines()
for red in ["instance/nova/", "stranica/"]:
    if red not in redovi:
        redovi.append(red)
with open(".gitignore", "w", encoding="utf-8") as f:
    f.write("\n".join(redovi) + "\n")

print("2. Provjeravam da li se stranica moze napraviti (oko pola minute)")
proba = subprocess.run([sys.executable, "online/napravi_stranicu.py"])
dobro = proba.returncode == 0 and os.path.exists("stranica/projekat.zip")
shutil.rmtree("stranica", ignore_errors=True)
if not dobro:
    sys.exit("NE RADI. Posalji sliku ovog terminala.")
print("  radi")

# Adresa se sastavlja iz adrese tvog repozitorija
adresa = subprocess.run(["git", "remote", "get-url", "origin"],
                        capture_output=True, text=True).stdout.strip()
dio = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?/?$", adresa)
if not dio:
    sys.exit("Nisam nasao adresu repozitorija. Posalji sliku ovog terminala.")
korisnik, repo = dio.groups()
link = "https://" + korisnik.lower() + ".github.io/" + repo + "/"

if os.path.exists("README.md"):
    with open("README.md", encoding="utf-8-sig") as f:
        readme = f.read()
    if link not in readme and "\n## " in readme:
        tekst = ("\n**Aplikacija radi i bez instalacije: " + link + "**\n\nTu isti Python kod radi "
                 "u browseru, pomoću alata [Pyodide](https://pyodide.org). Stranica se sama\n"
                 "objavi poslije svakog `git push` (folder `online/` i `.github/workflows/stranica.yml`).\n")
        readme = readme.replace("\n## ", tekst + "\n## ", 1)
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(readme)
        print("  link je dodan u README.md")

print("\nGOTOVO.")
print("Postavke stranice: https://github.com/" + korisnik + "/" + repo + "/settings/pages")
print("Tvoj link:         " + link)
