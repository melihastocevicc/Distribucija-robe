# Pravi folder "stranica" za GitHub Pages. Pokrece ga GitHub poslije svakog git push.
# Python kod projekta se ne mijenja, samo se pakuje da radi u browseru.
import os
import shutil
import subprocess
import sys
import zipfile

KORIJEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(KORIJEN)
sys.path.insert(0, KORIJEN)
from aplikacija import app

# 1. Stranica: ista kao na racunaru, ali s putanjama koje rade na GitHubu
shutil.rmtree("stranica", ignore_errors=True)
shutil.copytree("static", "stranica/static")
for ime in ["bez_servera.js", "python_radnik.js"]:
    shutil.copy("online/" + ime, "stranica/" + ime)

html = app.test_client().get("/").get_data(as_text=True)
html = html.replace('="/static/', '="static/')
html = html.replace("<body>", '<body>\n<script src="bez_servera.js"></script>', 1)
with open("stranica/index.html", "w", encoding="utf-8") as izlaz:
    izlaz.write(html)

# 2. Biblioteke (Flask i requests) koje Python treba u browseru
subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--target",
                "stranica/biblioteke", "-r", "requirements.txt"], check=True)

# 3. Kod, podaci i biblioteke idu u jedan zip koji browser raspakuje
with zipfile.ZipFile("stranica/projekat.zip", "w", zipfile.ZIP_DEFLATED) as paket:
    for ime in os.listdir("."):
        if ime.endswith(".py"):
            paket.write(ime)
    for folder in ["instance/mala", "instance/velika", "benchmark"]:
        for ime in os.listdir(folder):
            paket.write(folder + "/" + ime)
    paket.write("podaci/bingo_ocisceni.csv")
    for folder, _, imena in os.walk("stranica/biblioteke"):
        for ime in imena:
            if ime.endswith((".py", "METADATA", ".pem")):
                putanja = os.path.join(folder, ime)
                paket.write(putanja, os.path.relpath(putanja, "stranica/biblioteke"))
shutil.rmtree("stranica/biblioteke")
print("Napravljen folder stranica")
