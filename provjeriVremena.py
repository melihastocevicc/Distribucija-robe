import csv

with open("podaci/minute_velika.csv", encoding="utf-8") as datoteka:
    minute = [[float(x) for x in red] for red in csv.reader(datoteka)]

# Voznja od centra do marketa i nazad, u satima
povratno = []
for j in range(1, len(minute)):
    sati = (minute[0][j] + minute[j][0]) / 60
    povratno.append((sati, j))

for granica in range(6, 15):
    broj = sum(1 for sati, j in povratno if sati <= granica)
    print("Do", granica, "h voznje tamo i nazad:", broj, "marketa")

print("Najduze voznje:")
povratno.sort(reverse=True)
for sati, j in povratno[:10]:
    print("Market", j, "-", round(sati, 1), "h")