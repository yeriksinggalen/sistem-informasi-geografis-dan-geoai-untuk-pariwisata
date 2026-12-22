"""Studi kasus 13.8: paparan daya tarik wisata terhadap banjir sungai (model JRC RP100).

Memeriksa ulang posisi 92 titik terhadap batas kabupaten BIG, lalu menghitung
jumlah titik per kategori dan menulis Ringkasan.csv di folder kerja.
Jalankan: python3 ringkasan.py ../data
Hanya memakai pustaka bawaan Python 3.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

data = Path(sys.argv[1] if len(sys.argv) > 1 else "../data")


def di_dalam_cincin(x, y, cincin):
    dalam = False
    for (x1, y1), (x2, y2) in zip(cincin, cincin[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            dalam = not dalam
    return dalam


def di_dalam(titik, geometri):
    poligon = geometri["coordinates"]
    if geometri["type"] == "Polygon":
        poligon = [poligon]
    return any(
        di_dalam_cincin(*titik, p[0]) and not any(di_dalam_cincin(*titik, lubang) for lubang in p[1:])
        for p in poligon
    )


def kelas(p):
    """Urutan aturan penting: perairan dan piksel meragukan diperiksa sebelum kedalaman."""
    if p["perairan_permanen"]:
        return "Perairan permanen"
    if p["flag_spurious"]:
        return "Piksel meragukan"
    if p["depth_m"] is not None and p["depth_m"] > 0:
        return "Kedalaman termodelkan"
    return "Tanpa nilai model"


batas = json.loads((data / "Batas-Wilayah.geojson").read_text(encoding="utf-8"))["features"]
titik = json.loads((data / "Titik-DTW.geojson").read_text(encoding="utf-8"))["features"]
wilayah = {b["properties"]["kabupaten"]: b["geometry"] for b in batas}

for t in titik:
    p = t["properties"]
    if not di_dalam(t["geometry"]["coordinates"], wilayah[p["kabupaten"]]):
        raise SystemExit(f"{p['nama']} berada di luar batas {p['kabupaten']}")

jumlah = Counter(kelas(t["properties"]) for t in titik)
with open("Ringkasan.csv", "w", newline="", encoding="utf-8") as f:
    tulis = csv.writer(f)
    tulis.writerow(["Kategori", "Jumlah titik"])
    tulis.writerows(sorted(jumlah.items()))
print(f"{len(titik)} titik di dalam batas:", dict(sorted(jumlah.items())))
