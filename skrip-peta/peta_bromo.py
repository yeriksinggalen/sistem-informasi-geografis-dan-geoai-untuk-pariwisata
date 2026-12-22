"""Bab 8.8 - Klasifikasi tutupan lahan Bromo-Tengger dengan Random Forest (A3, empat panel, 1:150.000)."""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *
from osgeo import gdal
import numpy as np
gdal.UseExceptions()

JUDUL = "Klasifikasi Tutupan Lahan Bromo–Tengger"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 08", "Subbab 8.8", 32749, JUDUL)
H_, RBI, SKALA = os.path.join(D, "hasil"), os.path.join(D, "Bromo-RBI.gpkg"), 150000
P, Q = Qgis.LabelPlacement, Qgis.LabelQuadrantPosition

# --- angka lembar = JSON = CSV = raster hasil
R = json.load(open(os.path.join(H_, "Agreement.json")))
K = list(csv.DictReader(open(os.path.join(H_, "Per-class.csv"), encoding="utf-8-sig")))
CM = np.array(R["cm"])
baca = lambda n: gdal.Open(os.path.join(H_, n + ".tif")).ReadAsArray()
ref, pred, blok, cocok = (baca(n) for n in ("Referensi-kelompok", "Prediksi-RF", "Pembagian-spasial", "Agreement-holdout"))
uji = blok == 2
assert uji.sum() == R["n_test"] == CM.sum()
assert (np.array([[((ref == i) & (pred == j) & uji).sum() for j in range(1, 6)] for i in range(1, 6)]) == CM).all()
assert (cocok == 1).sum() == np.trace(CM) and (cocok == 2).sum() == CM.sum() - np.trace(CM)
assert abs(np.trace(CM) / CM.sum() - R["accuracy"]) < 1e-9
for i, b in enumerate(K):
    assert b["kelas"] == R["classes"][str(i + 1)] and float(b["holdout_support"]) == CM[i].sum()
    assert abs(CM[i, i] / CM[i].sum() - float(b["recall"])) < 1e-9 and abs(CM[i, i] / CM[:, i].sum() - float(b["precision"])) < 1e-9
sah, total = int((pred > 0).sum()), pred.size

TANPA = "#e3e3e3"
warna = {1: 10, 2: 30, 3: 40, 4: 50, 5: 60}  # warna sama dengan palet WorldCover peta 5.8 dan 12.8
TUTUPAN = {k: (R["classes"][str(k)], WORLDCOVER[c][1]) for k, c in warna.items()}
BLOK = {1: ("Kandidat latih", "#cfd8c4"), 2: ("Blok uji", "#4d78a8"), 3: ("Penyangga, tidak dilatih", "#f2c45a")}
UJI = {1: ("Sama dengan referensi", "#2f6fa7"), 2: ("Berbeda dari referensi", "#e58a1f")}
ras = [palet(raster(os.path.join(H_, n + ".tif"), t), k) for n, t, k in (
    ("Referensi-kelompok", "Referensi WorldCover 2021", TUTUPAN), ("Prediksi-RF", "Prediksi Random Forest", TUTUPAN),
    ("Pembagian-spasial", "Pembagian blok", BLOK), ("Agreement-holdout", "Kesesuaian pada blok uji", UJI))]
cakupan = ras[0].extent()
W, H = cakupan.width() / SKALA * 1000, cakupan.height() / SKALA * 1000  # seluruh cakupan data

def pilih(daftar):
    """gid toponim BIG menurut nama dan letak perkiraan (lintang/bujur)."""
    v, ids = vektor(RBI, "toponim", "cari"), {}
    for n, x, y in daftar:
        calon = [(f.geometry().distance(QgsGeometry.fromPointXY(QgsPointXY(x, y))), f.id()) for f in v.getFeatures() if f["NAMOBJ"] == n]
        d, ids[n] = min(calon); assert d < 0.002, n
    return ids
def titik_nama(nama, daftar, simbol, format_, kuadran):
    ids = pilih(daftar)
    v = vektor(RBI, "toponim", nama, f"gid IN ({','.join(map(str, ids.values()))})")
    assert v.featureCount() == len(daftar)
    v.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple(simbol)))
    labeli(v, "\"NAMOBJ\"", format_, P.OverPoint, 9, z=8, semua=True, kuadran=Q.Right)
    s = v.labeling().settings(); s.dist, s.distUnits = 0, MM
    sisi = lambda k: "CASE " + " ".join(f"WHEN \"NAMOBJ\"='{n}' THEN {k(q)}" for n, q in kuadran.items()) + " END"
    s.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.OffsetQuad, QgsProperty.fromExpression(sisi(lambda q: {"atas": 1, "kiri": 3, "kanan": 5, "bawah": 7}[q])))
    s.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.OffsetXY, QgsProperty.fromExpression(
        sisi(lambda q: {"atas": "'0,-1.4'", "kiri": "'-1.6,0'", "kanan": "'1.6,0'", "bawah": "'0,1.4'"}[q])))
    s.offsetUnits = MM
    v.setLabeling(QgsVectorLayerSimpleLabeling(s)); return v
gunung = titik_nama("Puncak gunung", [("G. Batok", 112.9451, -7.9333), ("G. Bromo", 112.9508, -7.9427), ("G. Kursi", 112.9531, -7.9594), ("G. Widodaren", 112.9331, -7.9495)],
    {"name": "triangle", "color": "#5b2c0f", "outline_color": "#ffffff", "outline_width": "0.3", "size": "2.6"}, fmt(7.5, True, warna="#4a2208", halo=0.75),
    {"G. Batok": "atas", "G. Bromo": "kanan", "G. Kursi": "kanan", "G. Widodaren": "kiri"})
kampung = titik_nama("Permukiman", [("Tosari", 112.8986, -7.8809), ("Wonokitri", 112.9118, -7.8915), ("Cemorolawang", 112.9667, -7.9214), ("Ngadas", 112.9045, -7.9825)],
    {"name": "circle", "color": "#111111", "outline_color": "#ffffff", "outline_width": "0.3", "size": "1.6"}, fmt(7, warna="#111111", halo=0.75),
    {"Tosari": "kiri", "Wonokitri": "kanan", "Cemorolawang": "atas", "Ngadas": "kanan"})
jalan, kelas_jalan = layer_jalan(RBI, cakupan, crs, 0.6, tanpa=("Jalan setapak", "Jalan lain"))
batas = layer_batas(RBI, cakupan, crs, (2,), halo=True)
nas, reg, ne = layer_inset("Jawa Timur", ("Pasuruan", "Probolinggo", "Malang", "Lumajang"))
atas = [gunung, kampung, batas, jalan]
p.addMapLayers(atas + ras + [nas, reg, ne])

L = Lembar(p, "Klasifikasi Tutupan Lahan Bromo–Tengger (A3)")
peta, TP = [], 117
for n, j in enumerate(("REFERENSI ESA WORLDCOVER 2021", "PREDIKSI RANDOM FOREST", "PEMBAGIAN BLOK LATIH DAN UJI", "KESESUAIAN PADA BLOK UJI")):
    xp, y0 = L.KIRI + 8.5 + (n % 2) * (W + 15.5), L.ATAS + (n // 2) * TP
    L.teks(f"{'ABCD'[n]}.  {j}", xp, y0 + 1.3, W, 4.5, 9, True)
    m = L.peta(xp, y0 + 12.5, W, H, atas + [ras[n]], cakupan, SKALA, crs, TANPA, f"Panel {'ABCD'[n]}")
    L.grid(m, 4000, 2); peta.append(m)
xs = L.KIRI + 2 * (W + 15.5) + 0.5; ws = L.xk - xs - 4
yb = L.ATAS + 2 * TP
L.garis(L.KIRI, L.ATAS + TP, L.xk, L.ATAS + TP); L.garis(L.KIRI, yb, L.xk, yb); L.garis(xs, L.ATAS, xs, yb)
isi = lambda k, akhir: [(w_, n_) for n_, w_ in k.values()] + [(TANPA, akhir)]
y = L.ATAS + 2
L.teks("TUTUPAN (A, B)", xs + 2.5, y, ws, 4, 8, True)
y = L.daftar(xs + 2.5, y + 5.5, ws, isi(TUTUPAN, "Tidak valid"), 5.6)
L.legenda(xs + 2.5, y + 3, ws, [("Peta dasar", [gunung, kampung, batas, jalan])])
y = L.ATAS + TP + 2
L.teks("BLOK 2 km (C)", xs + 2.5, y, ws, 4, 8, True)
y = L.daftar(xs + 2.5, y + 5.5, ws, isi(BLOK, "Tidak valid"), 7)
L.teks("HASIL UJI (D)", xs + 2.5, y + 5, ws, 4, 8, True)
L.daftar(xs + 2.5, y + 10.5, ws, isi(UJI, "Di luar blok uji atau tidak valid"), 8)

y, x = yb + 2, L.KIRI + 3
pc = lambda v, d=1: angka(float(v) * 100, d) + "%"
L.teks("KESESUAIAN PER KELAS PADA BLOK UJI", x, y, 116, 4, 8, True)
L.tabel(x, y + 5, [("Kelas", 31, "kiri"), ("Piksel uji", 19, "kanan"), ("Sampel latih", 21, "kanan"), ("Presisi", 15, "kanan"), ("Recall", 15, "kanan"), ("F1", 13, "kanan")],
        [[b["kelas"], angka(float(b["holdout_support"])), angka(int(b["train_n"])), pc(b["precision"]), pc(b["recall"]), angka(float(b["f1"]), 3)] for b in K], 5, 7.5)
x += 114 + 6
L.teks("MATRIKS (PIKSEL): BARIS REFERENSI, KOLOM PREDIKSI", x, y, 112, 4, 8, True)
L.tabel(x, y + 5, [("Referensi", 29, "kiri")] + [(n, 16.5, "kanan") for n in ("Pohon", "Semak", "Budidaya", "Terbangun", "Terbuka")],
        [[TUTUPAN[i + 1][0]] + [angka(int(v)) for v in CM[i]] for i in range(5)], 5, 7.5)
x += 111.5 + 6
L.teks("RINGKASAN", x, y, 60, 4, 8, True)
L.tabel(x, y + 5, [("Ukuran", 38, "kiri"), ("Nilai", 24, "kanan")], [["Kesesuaian total", pc(R["accuracy"], 2)], ["Kesesuaian seimbang", pc(R["balanced_accuracy"], 2)],
        ["F1 makro", angka(R["macro_f1"], 3)], ["Kappa", angka(R["kappa"], 3)], ["Blok uji", f"{R['n_test_blocks']} dari {R['n_blocks_total']}"]], 5, 7.5)
L.teks("Kesesuaian dihitung terhadap ESA WorldCover, bukan terhadap survei lapangan, sehingga bukan akurasi lapangan.", L.KIRI + 3, y + 37, 290, 4, 7.5, True)

L.judul(JUDUL, "Provinsi Jawa Timur, citra 14 Juli 2021", "Peta 8.8", 32)
L.skala(peta[0], SKALA, 2, 4, ["Keempat panel memakai skala dan cakupan yang sama.", "Proyeksi: Transverse Mercator, UTM Zona 49 Selatan",
        "Datum: WGS 84 (EPSG:32749)", "Grid: UTM 4.000 m (garis) dan geografis 2′ (tik biru)", "Arah utara: utara grid UTM"], 44)
L.diagram(86, nas, reg, ne, (112.2, -8.5, 113.8, -7.45), peta[0])
L.uraian("SUMBER DATA", 55, [
    "1. Citra: Copernicus Sentinel-2A L2A melalui Earth Search (Element 84), 20 m.",
    "2. Referensi: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. CC BY 4.0.",
    f"3. Jalan dan toponim: {BIG25}. {BATAS_BIG}. {AKSES}", "4. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 7.5)
L.uraian("CATATAN", L.BAWAH - L.y, [
    f"• Model dilatih dengan {angka(R['n_train'])} sampel di luar blok uji. Piksel valid {angka(sah)} dari {angka(total)} ({pc(sah / total, 2)}).",
    "• Prediksi tanaman budidaya dan terbangun lemah (presisi rendah); jangan dipakai sebagai dasar zonasi.",
    "• Kelas mengikuti ESA WorldCover; semak dan rumput digabung.",
    "• Jendela kajian bukan batas taman nasional. Batas administrasi bukan rujukan resmi.", TATA], 7.5, True)
L.simpan(os.path.join(PROYEK, "Bromo-SNI.qgz"), os.path.join(KELUAR, "Bromo-Layout"))
print("skala:", [m.scale() for m in peta], kelas_jalan); sys.stdout.flush(); os._exit(0)
