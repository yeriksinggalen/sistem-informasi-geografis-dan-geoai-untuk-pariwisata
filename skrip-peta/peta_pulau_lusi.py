"""Bab 7.8 - Indeks vegetasi dan air di sekitar Pulau Lusi, 2020 dan 2025 (A3, empat panel, 1:100.000)."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *
from osgeo import gdal
import numpy as np
gdal.UseExceptions()

JUDUL = "Indeks Vegetasi dan Air di Sekitar Pulau Lusi"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 07", "Subbab 7.8", 32749, JUDUL)
H_, DATA, RBI, SKALA = os.path.join(D, "hasil"), os.path.join(D, "Pulau-Lusi.gpkg"), os.path.join(D, "Pulau-Lusi-RBI.gpkg"), 100000
P, Q = Qgis.LabelPlacement, Qgis.LabelQuadrantPosition

# --- angka lembar = CSV = raster hasil
C = {(b["year"], b["area"], b["index"]): b for b in csv.DictReader(open(os.path.join(H_, "Ringkasan.csv"), encoding="utf-8-sig"))}
SEMUA, RADIUS = "Seluruh cakupan", "Radius 1,5 km dari pin SISParnas"
baca = lambda n: gdal.Open(os.path.join(H_, n + ".tif")).ReadAsArray()
mask = baca("Mask-bersama") > 0
AMBANG = {"NDVI": 0.4, "MNDWI": 0.0}
for idx in ("NDVI", "MNDWI"):
    for th in ("2020", "2025"):
        v = baca(f"{idx}-{th}")[mask].astype(float); b = C[(th, SEMUA, idx)]
        assert len(v) == int(b["valid_pixels"]) and mask.size == int(b["total_pixels"])
        assert abs(np.median(v) - float(b["median"])) < 1e-4 and abs((v > AMBANG[idx]).mean() * 100 - float(b["above_pct"])) < 1e-2
        assert float(b["threshold"]) == AMBANG[idx]

KELAS = {"NDVI": {1: ("−1 sampai <0", "#9fb7cb"), 2: ("0 sampai <0,2", "#e9d9b0"), 3: ("0,2 sampai <0,4", "#cddd86"), 4: ("0,4 sampai <0,6", "#74ad52"), 5: ("0,6 sampai 1", "#1d5a34")},
         "MNDWI": {1: ("−1 sampai <−0,5", "#8a5a34"), 2: ("−0,5 sampai <0", "#e6cba0"), 3: ("0 sampai <0,5", "#86c4dd"), 4: ("0,5 sampai 1", "#17628f")}}
TANPA = "#e3e3e3"
ras = {(i, t): palet(raster(os.path.join(H_, f"{i}-{t}-kelas.tif"), f"{i} {t}"), KELAS[i]) for i in KELAS for t in ("2020", "2025")}
cakupan = ras["NDVI", "2020"].extent()
W, H = cakupan.width() / SKALA * 1000, cakupan.height() / SKALA * 1000  # 109,8 x 100 mm: seluruh cakupan data

pin = vektor(DATA, "pin_sisparnas", "Pin SISParnas (perkiraan lokasi)")
pin.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({"name": "circle", "color": "#c8102e", "outline_color": "#ffffff", "outline_width": "0.45", "size": "3"})))
labeli(pin, "'Pulau Lusi'", fmt(9, True, warna="#7a0a1c", halo=0.8), P.OverPoint, 10, z=9, semua=True, kuadran=Q.Above)
s = pin.labeling().settings(); s.yOffset, s.offsetUnits = -2.4, MM; pin.setLabeling(QgsVectorLayerSimpleLabeling(s))
radius = vektor(DATA, "radius_1500m", "Radius analisis 1,5 km"); radius.setRenderer(QgsSingleSymbolRenderer(tepi("#c8102e", 0.45, "2.2;1")))
def nama(isi, x, y, f):
    v = nama_layer(RBI, "toponim", isi, f"'{isi}'", f, f"gid IN (SELECT min(gid) FROM toponim WHERE replace(upper(NAMOBJ),' ','')='{isi.upper().replace(' ', '')}')", P.OverPoint, 8)
    assert v.featureCount() == 1, isi
    posisi_label(v, x, y, 32749); return v
AIRF, KAMP = fmt(8.5, False, True, AIR_TEKS, SERIF, 0.7), fmt(7.5, True, warna="#222222", halo=0.7)
label = [nama("Selat Madura", 711300, 9163600, fmt(12, False, True, AIR_TEKS, SERIF, 0.8)), nama("Kali Porong", 704350, 9164950, AIRF),
         nama("Pulokerto", 706500, 9158900, KAMP), nama("Gerongan", 704300, 9158900, KAMP)]
nas, reg, ne = layer_inset("Jawa Timur", ("Sidoarjo", "Pasuruan"))
atas = [pin, radius] + label
p.addMapLayers(atas + list(ras.values()) + [nas, reg, ne])

L = Lembar(p, "Indeks Vegetasi dan Air Pulau Lusi (A3)")
TGL = {"2020": "17 SEPTEMBER 2020", "2025": "23 SEPTEMBER 2025"}
peta, TP = [], 119.5
for n, (idx, th) in enumerate(ras):
    xp, y0 = L.KIRI + 8.5 + (n % 2) * (W + 15.5), L.ATAS + (n // 2) * TP
    L.teks(f"{'ABCD'[n]}.  {idx}, {TGL[th]}", xp, y0 + 1.3, W, 4.5, 9, True)
    m = L.peta(xp, y0 + 12.5, W, H, atas + [ras[idx, th]], cakupan, SKALA, crs, TANPA, f"Panel {'ABCD'[n]}")
    L.grid(m, 2000, 2); peta.append(m)
xs = L.KIRI + 2 * (W + 15.5) + 1; ws = L.xk - xs - 6
yb = L.ATAS + 2 * TP
L.garis(L.KIRI, L.ATAS + TP, L.xk, L.ATAS + TP); L.garis(L.KIRI, yb, L.xk, yb); L.garis(xs, L.ATAS, xs, yb)
ARTI = {"NDVI": "NDVI menggambarkan kehijauan vegetasi: (B8 − B4) / (B8 + B4). Makin tinggi nilainya, makin rapat dan hijau vegetasinya.",
        "MNDWI": "MNDWI menonjolkan air: (B3 − B11) / (B3 + B11). Nilai positif umumnya air atau permukaan sangat basah."}
for i, idx in enumerate(KELAS):
    y = L.ATAS + i * TP + 2
    L.teks(f"KELAS {idx}", xs + 3, y, ws, 4, 8, True)
    y = L.daftar(xs + 3, y + 6, ws, [(w_, n_) for n_, w_ in KELAS[idx].values()] + [(TANPA, "Tidak valid pada dua tanggal")], 6.2)
    L.teks(ARTI[idx], xs + 3, y + 3, ws, 24, 7.5)
    if i == 0:
        L.legenda(xs + 3, y + 25, ws, [("Penanda", [pin, radius])])
    else:
        L.teks("Kelas bersifat deskriptif untuk membaca pola, bukan klasifikasi tutupan lahan yang sudah diuji.", xs + 3, y + 25, ws, 16, 7.5)

y = yb + 2
L.teks("RINGKASAN INDEKS PADA PIKSEL VALID BERSAMA", L.KIRI + 3, y, 200, 4, 8, True)
f3 = lambda v: angka(float(v), 3)
baris = []
for area, nm in ((RADIUS, "Radius 1,5 km dari pin"), (SEMUA, "Seluruh cakupan peta")):
    for idx in KELAS:
        a, b, c = C["2020", area, idx], C["2025", area, idx], C["2025 minus 2020", area, idx]
        assert a["valid_pixels"] == b["valid_pixels"]
        baris.append([nm, idx, f"{angka(int(a['valid_pixels']))} ({angka(float(a['valid_pct']), 2)}%)", f3(a["median"]), f3(b["median"]), f3(c["median"]),
                      f"> {angka(AMBANG[idx], 1)}", angka(float(a["above_pct"]), 1) + "%", angka(float(b["above_pct"]), 1) + "%"])
L.tabel(L.KIRI + 3, y + 5.3, [("Wilayah", 48, "kiri"), ("Indeks", 18, "kiri"), ("Piksel valid", 40, "kanan"), ("Median 2020", 28, "kanan"), ("Median 2025", 28, "kanan"),
        ("Median selisih piksel*", 40, "kanan"), ("Ambang", 25, "kanan"), ("Luas > ambang 2020", 37, "kanan"), ("Luas > ambang 2025", 37, "kanan")], baris, 5)
L.teks("* Median dari selisih tiap pasangan piksel (2025 − 2020); tidak sama dengan selisih kedua median.", L.KIRI + 3, y + 31.5, 200, 4, 7)

L.judul(JUDUL, "Muara Kali Porong, Provinsi Jawa Timur, 2020 dan 2025", "Peta 7.8", 32)
L.skala(peta[0], SKALA, 1, 5, ["Keempat panel memakai skala dan cakupan yang sama.", "Proyeksi: Transverse Mercator, UTM Zona 49 Selatan",
        "Datum: WGS 84 (EPSG:32749)", "Grid: UTM 2.000 m (garis) dan geografis 2′ (tik biru)", "Arah utara: utara grid UTM"], 44)
L.diagram(90, nas, reg, ne, (112.2, -8.05, 113.4, -7.15), peta[0])
L.uraian("SUMBER DATA", 47, [
    "1. Citra: Copernicus Sentinel-2A L2A melalui Earth Search (Element 84), 20 m. Contains modified Copernicus Sentinel data [2020, 2025].",
    "2. Pin lokasi: SISParnas, Kementerian Pariwisata (belum diverifikasi dinas setempat).",
    f"3. Toponim: {BIG25}. {AKSES}", "4. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 8)
L.uraian("CATATAN", L.BAWAH - L.y, [
    "• Lingkaran adalah jendela analisis, bukan batas Pulau Lusi.",
    "• Dua tanggal pengamatan bukan bukti tren atau perubahan permanen. Pasang surut, sedimen, atmosfer, dan musim ikut memengaruhi nilai.",
    "• Hanya piksel yang valid pada kedua tanggal (SCL kelas 4, 5, 6) yang dibandingkan.", TATA], 8, True)
L.simpan(os.path.join(PROYEK, "Pulau-Lusi-SNI.qgz"), os.path.join(KELUAR, "Pulau-Lusi-Layout"))
print("skala:", [m.scale() for m in peta]); sys.stdout.flush(); os._exit(0)
