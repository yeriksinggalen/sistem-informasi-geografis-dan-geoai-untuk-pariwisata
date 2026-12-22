"""Bab 12.8 - Tutupan lahan Pulau Komodo, Padar, dan Rinca 2021 (A3, 1:250.000)."""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *
from osgeo import gdal
import numpy as np
gdal.UseExceptions()

JUDUL = "Tutupan Lahan Pulau Komodo, Padar, dan Rinca"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 12", "Subbab 12.8", 32750, JUDUL)
KELUAR = os.path.join(KELUAR, "Output") if len(sys.argv) < 2 else KELUAR
RBI, SKALA = os.path.join(D, "Data", "Komodo-RBI.gpkg"), 250000

# --- angka lembar = CSV = JSON = raster
R = json.load(open(os.path.join(D, "Output", "Ringkasan.json")))["islands"]
T = list(csv.DictReader(open(os.path.join(D, "Output", "Tutupan-Lahan-Per-Pulau.csv"), encoding="utf-8-sig")))
sumber = gdal.Open(os.path.join(D, "Data", "WorldCover-Komodo-10m.tif"))
wc, pulau_id = sumber.ReadAsArray(), gdal.Open(os.path.join(D, "Data", "Komodo-3-Pulau-ID.tif")).ReadAsArray()
PULAU = ["Komodo", "Padar", "Rinca"]
for i, n in enumerate(PULAU, 1):
    isi = wc[pulau_id == i]
    assert isi.size == R[n]["pixels"] and abs(isi.size / 1e4 - R[n]["area_km2"]) < 1e-6
    baris = [b for b in T if b["Pulau"] == n]
    assert {int(b["Kode WorldCover"]) for b in baris} == set(np.unique(isi).tolist())
    for b in baris:
        px = int((isi == int(b["Kode WorldCover"])).sum())
        assert px == int(b["Piksel 10m"]) and abs(px / 1e4 - float(b["Luas km2"])) < 1e-9
        assert abs(px / isi.size * 100 - float(b["Persen daratan terklasifikasi"])) < 1e-9
NAMA = {int(b["Kode WorldCover"]): b["Kelas"] for b in T}

tutupan = raster(os.path.join(D, "Data", "WorldCover-Komodo-10m.tif"), "Tutupan lahan ESA WorldCover 2021")
W, H = 248, 218  # sedikit di dalam cakupan data agar tepi miring tanpa data tidak ikut
cakupan = cakupan_pas(tutupan.extent().center(), W, H, SKALA); assert tutupan.extent().contains(cakupan)
g = sumber.GetGeoTransform()
k0, k1 = int((cakupan.xMinimum() - g[0]) / 10), int((cakupan.xMaximum() - g[0]) / 10)
b0, b1 = int((g[3] - cakupan.yMaximum()) / 10), int((g[3] - cakupan.yMinimum()) / 10)
muka = wc[b0:b1, k0:k1]; kosong = int((muka == 0).sum())
assert (pulau_id[b0:b1, k0:k1] > 0).sum() == (pulau_id > 0).sum()  # ketiga pulau utuh di muka peta
ada = [k for k in (10, 20, 30, 40, 50, 60, 90, 95) if (muka == k).any()]
KELAS = {k: (NAMA[k], WORLDCOVER[k][1]) for k in ada}
palet(tutupan, {**KELAS, 80: ("Perairan", AIR)})

CINCIN = [167, 168, 178, 180, 181, 200, 201, 202]  # garis tertutup > 5 ha tanpa satu pun piksel daratan WorldCover
pantai = layer_pantai(RBI, 0.15, CINCIN)
utama = titik_nama(RBI, "Nama pulau utama", [("Pulau Komodo", 119.4585, -8.5628, "tengah"), ("Pulau Padar Besar", 119.584, -8.6533, "bawah", "Pulau Padar"),
    ("Pulau Rinca", 119.6754, -8.6977, "tengah"), ("Pulau Flores", 119.8461, -8.6806, "tengah", "Flores")], None, fmt(11, True, warna="#1a1a1a", halo=0.9))
kecil = titik_nama(RBI, "Nama pulau lain", [("Gili Motang", 119.7831, -8.8074, "tengah"), ("Nusa Kode", 119.6502, -8.7978, "tengah"), ("Pulau Sebayur Besar", 119.7152, -8.5075, "kiri"),
    ("Gili Lawa Laut", 119.5735, -8.4478, "atas"), ("Pulau Mesa", 119.7467, -8.5267, "bawah"), ("Pulau Kanawa", 119.7572, -8.4938, "atas"), ("Pulau Bidadari", 119.8352, -8.4798, "kiri")],
    None, fmt(7.5, True, warna="#222222", halo=0.7))
desa = titik_nama(RBI, "Permukiman", [("Komodo", 119.4882, -8.5902, "kiri"), ("Rinca", 119.787, -8.6204, "kiri"), ("Papagaran", 119.7108, -8.5717, "kanan"), ("Warloka", 119.8116, -8.6009, "kanan")],
    {"name": "circle", "color": "#111111", "outline_color": "#ffffff", "outline_width": "0.3", "size": "1.6"}, fmt(7.5, warna="#111111", halo=0.7))
LAUT = fmt(12, False, True, AIR_TEKS, SERIF, 0.6)
laut = titik_nama(RBI, "Nama laut dan selat", [("Laut Flores", 119.6622, -8.4313, "tengah"), ("Selat Sumba", 119.5525, -8.8212, "tengah"),
    ("Selat Sape", 119.3561, -8.4397, "tengah")], None, LAUT)
selat = titik_nama(RBI, "Nama selat sempit", [("Selat Lintah", 119.5203, -8.6553, "tengah"), ("Selat Molo", 119.7934, -8.681, "tengah")], None, fmt(8.5, False, True, AIR_TEKS, SERIF, 0.6))
nas, reg, ne = layer_inset("Nusa Tenggara Timur", "Manggarai Barat")
atas = [utama, desa, kecil, laut, selat, pantai]
p.addMapLayers(atas + [tutupan, nas, reg, ne])

L = Lembar(p, "Tutupan Lahan Komodo, Padar, dan Rinca (A3)")
X = L.KIRI + 8.5
L.teks("TUTUPAN LAHAN ESA WORLDCOVER 2021 DI KEPULAUAN KOMODO DAN SEKITARNYA", X, L.ATAS + 1.3, W, 4.5, 9, True)
m = L.peta(X, L.ATAS + 12.5, W, H, atas + [tutupan], cakupan, SKALA, crs, "#e3e3e3", "Peta utama")
L.grid(m, 10000, 10)
xs, yb = X + W + 8.5, L.ATAS + 12.5 + H + 7.5
L.garis(xs, L.ATAS, xs, yb); L.garis(L.KIRI, yb, L.xk, yb)
x, w, y = xs + 3, L.xk - xs - 4, L.ATAS + 2
L.teks("LEGENDA", x, y, w, 4, 8, True)
L.teks("Tutupan lahan", x, y + 7, w, 4, 7.5, True)
y = L.daftar(x, y + 12, w, [(c, n) for n, c in KELAS.values()] + [(AIR, "Perairan")] + ([("#e3e3e3", "Tanpa data")] if kosong else []), 7.5)
L.legenda(x, y + 3, w, [("Peta dasar", [desa, pantai])])
y = yb + 2
L.teks("LUAS TUTUPAN LAHAN TIAP PULAU (km², PERSEN DARATAN DALAM KURUNG)", L.KIRI + 3, y, 290, 4, 8, True)
semua = sorted(NAMA)
def sel(n, k):
    b = next((b for b in T if b["Pulau"] == n and int(b["Kode WorldCover"]) == k), None)
    if b is None: return "–"
    v, q = float(b["Luas km2"]), float(b["Persen daratan terklasifikasi"])
    return f"{angka(v, 4)} ({angka(q, 2) if q >= 0.005 else '<0,01'})"
PENDEK = {60: "Terbuka/jarang", 90: "Lahan basah herba"}
yt = L.tabel(L.KIRI + 3, y + 5.5, [("Pulau", 23, "kiri")] + [(PENDEK.get(k, NAMA[k]), 32, "kanan") for k in semua] + [("Jumlah", 22, "kanan")],
        [[f"Pulau {n}"] + [sel(n, k) for k in semua] + [angka(R[n]["area_km2"], 4)] for n in PULAU], 5.8, 7)
L.teks("Luas dihitung dari piksel 10 m di dalam gugus daratan tiap pulau, tanpa pulau kecil yang terpisah; bukan luas resmi pulau atau taman nasional.", L.KIRI + 3, yt + 1.2, 295, 4, 7.5)

L.judul(JUDUL, "Kabupaten Manggarai Barat, Nusa Tenggara Timur, 2021", "Peta 12.8", 32)
L.skala(m, SKALA, 5, 3, ["Proyeksi: Transverse Mercator, UTM Zona 50 Selatan", "Datum: WGS 84 (EPSG:32750)", "Grid: UTM 10.000 m (garis) dan geografis 10′ (tik biru)", "Arah utara: utara grid UTM"], 42)
L.diagram(90, nas, reg, ne, (118.7, -9.1, 121.0, -8.0), m)
L.uraian("SUMBER DATA", 42, [
    "1. Tutupan lahan: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. CC BY 4.0, doi 10.5281/zenodo.7254221.",
    f"2. Garis pantai dan toponim: {BIG25}. {AKSES}", "3. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 7.5)
L.uraian("CATATAN", L.BAWAH - L.y, [
    "• Kelas mengikuti ESA WorldCover, belum diuji di lapangan, dan tidak disetarakan dengan klasifikasi SNI.",
    "• Data satu tahun tidak menunjukkan tren, mutu ekosistem, atau dampak pariwisata. Padang rumput dapat berupa savana alami, bukan tanda kerusakan.",
    f"* {len(CINCIN)} garis putus-putus di laut berasal dari RBI. RBI tidak menyebut jenisnya, dan WorldCover 2021 tidak mendeteksi daratan di dalamnya.",
    "• Batas Taman Nasional Komodo tidak digambar.", TATA], 7.5, True)
L.simpan(os.path.join(PROYEK, "Komodo-SNI.qgz"), os.path.join(KELUAR, "Komodo-Layout"))
print("skala:", m.scale(), "piksel tanpa data di muka peta:", kosong, ada); sys.stdout.flush(); os._exit(0)
