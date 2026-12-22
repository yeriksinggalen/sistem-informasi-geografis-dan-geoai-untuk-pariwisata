"""Bab 2.8 - Model data vektor dan raster di Kota Lama Semarang (A3, dua panel, 1:10.000)."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *

JUDUL = "Model Data Vektor dan Raster di Kota Lama Semarang"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 02", "Subbab 2.8", 32749, JUDUL)
OSM, RBI, SKALA = os.path.join(D, "Kota-Lama-OSM.gpkg"), os.path.join(D, "Kota-Lama-RBI.gpkg"), 10000
P, Q = Qgis.LabelPlacement, Qgis.LabelQuadrantPosition

T = list(csv.DictReader(open(os.path.join(D, "Titik-destinasi.csv"))))
S = next(csv.DictReader(open(os.path.join(D, "DSM-summary.csv"))))
dsm = raster(os.path.join(D, "Kota-Lama-DSM30m.tif"), "Tinggi permukaan (DSM 30 m)")
st = dsm.dataProvider().bandStatistics(1)  # angka lembar = CSV = raster
assert int(S["n_valid_pixels"]) == dsm.width() * dsm.height() == st.elementCount
for a, b in ((st.minimumValue, "min_m"), (st.maximumValue, "max_m"), (st.mean, "mean_m")):
    assert abs(a - float(S[b])) < 1e-4, b
DSM = [(0, "#e8f1f4", "≤ 0"), (2, "#fdf3cf", ">0–2"), (4, "#f8dc97", ">2–4"), (6, "#efb765", ">4–6"),
       (8, "#dc8b45", ">6–8"), (10, "#b4592f", ">8–10"), (None, "#6f2f1f", ">10")]
kelas_nilai(dsm, DSM)  # tetangga terdekat: bentuk sel 30 m sengaja terlihat

W, H = 150, 120
cakupan = cakupan_pas(dsm.extent().center(), W, H, SKALA)
assert dsm.extent().buffered(0.01).contains(cakupan)

titik = vektor(os.path.join(D, "Kota-Lama.gpkg"), "titik_destinasi", "Titik destinasi")
for f in titik.getFeatures():
    b = next(t for t in T if t["nama"] == f["nama"]); g = f.geometry().asPoint()
    assert abs(g.x() - float(b["longitude"])) < 1e-7 and abs(g.y() - float(b["latitude"])) < 1e-7
titik.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple(
    {"name": "circle", "color": "#c8102e", "outline_color": "#ffffff", "outline_width": "0.45", "size": "3.6"})))
labeli(titik, "\"nama\"", fmt(9.5, True, warna="#7a0a1c", halo=0.9), P.OverPoint, 10, z=9, semua=True)
s = titik.labeling().settings()
s.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.OffsetQuad, QgsProperty.fromExpression("CASE WHEN id=1 THEN 3 ELSE 5 END"))
s.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.OffsetXY, QgsProperty.fromExpression("CASE WHEN id=1 THEN '-2.6,0' ELSE '2.6,0' END"))
s.offsetUnits = MM; titik.setLabeling(QgsVectorLayerSimpleLabeling(s))

bangunan = vektor(OSM, "bangunan", "Bangunan"); bangunan.setRenderer(QgsSingleSymbolRenderer(bidang("#dcc3a6", "#a98a68", 0.06)))
air = vektor(OSM, "air_area", "Badan air"); air.setRenderer(QgsSingleSymbolRenderer(bidang("#b9dcf0", AIR_GARIS, 0.15)))
sungai = vektor(OSM, "sungai_garis", "Sungai/saluran"); sungai.setRenderer(QgsSingleSymbolRenderer(garis(AIR_GARIS, 0.5)))
labeli(sungai, "\"NAMOBJ\"", fmt(8.5, False, True, AIR_TEKS, SERIF, 0.6), P.Curved, 6, 0.6, ulang=120)
rel = vektor(OSM, "kereta", "Jalan kereta api"); rel.setRenderer(QgsSingleSymbolRenderer(rel_simbol(0.8)))
jalan, kelas_jalan = layer_jalan(OSM, cakupan, crs, 1.1)
labeli(jalan, "CASE WHEN \"REMARK\" IN ('Jalan Arteri','Jalan Kolektor') THEN \"NAMOBJ\" END", fmt(7, warna="#222222", halo=0.55), P.Curved, 5, 0.3, ulang=70)
batas = layer_batas(RBI, cakupan, crs)
kel = nama_layer(RBI, "area_desa", "Nama kelurahan", "upper(\"NAMOBJ\")", fmt(8.5, True, warna="#5a5a5a", halo=0.8), prioritas=9)
nas, reg, ne = layer_inset("Jawa Tengah", "Kota Semarang")
dasar = [batas, jalan, rel, sungai, air, bangunan]
p.addMapLayers([titik, kel] + dasar + [dsm, nas, reg, ne])

L = Lembar(p, "Model Data Vektor dan Raster Kota Lama (A3)")
X, TP, peta = L.KIRI + 8.5, 139.5, []
for i, (j, lay) in enumerate([("A.  MODEL VEKTOR: TITIK DESTINASI DAN PETA DASAR", [titik, kel] + dasar), ("B.  MODEL RASTER: DSM 30 m", [titik, dsm])]):
    y0 = L.ATAS + i * TP
    L.teks(j, X, y0 + 1.3, W, 4.5, 9, True)
    m = L.peta(X, y0 + 12.5, W, H, lay, cakupan, SKALA, crs, "#fbf8ee", f"Panel {'AB'[i]}")
    L.grid(m, 250, 0.25); peta.append(m)
XT = X + W + 8.5
L.garis(L.KIRI, L.ATAS + TP, L.xk, L.ATAS + TP); L.garis(XT, L.ATAS, XT, L.BAWAH)
x, w = XT + 4, L.xk - XT - 8

y = L.ATAS + 2
L.teks("KETERANGAN PANEL A: EMPAT TITIK DESTINASI", x, y, w, 4, 8, True)
y = L.tabel(x, y + 5.5, [("Nama", 34, "kiri"), ("Kategori", w - 82, "kiri"), ("Bujur (°BT)", 24, "kanan"), ("Lintang (°LS)", 24, "kanan")],
            [[t["nama"], t["kategori"], angka(float(t["longitude"]), 6), angka(-float(t["latitude"]), 6)] for t in T], 7.4)
L.garis(XT, y + 4, L.xk, y + 4); y += 6
L.teks("LEGENDA PANEL A", x, y, w, 4, 8, True)
L.legenda(x, y + 3, 42, [("Perhubungan", [jalan, rel])])
L.legenda(x + 45, y + 3, 42, [("Perairan", [sungai, air]), ("Permukaan", [bangunan])])
L.legenda(x + 90, y + 3, 43, [("Tema (panel A dan B)", [titik]), ("Batas administrasi", [batas])])
y += 44
L.garis(XT, y, L.xk, y)
L.teks("CARA MEMBACA", x, y + 2.5, w, 4, 8, True)
L.teks("Titik yang sama tampil pada kedua panel. Pada panel A setiap objek disimpan sebagai titik, garis, atau bidang dengan atributnya. "
       "Pada panel B wilayah yang sama dibagi menjadi sel 30 m × 30 m yang masing-masing menyimpan satu nilai tinggi permukaan. "
       "Bentuk sel sengaja dipertahankan (tetangga terdekat, tanpa penghalusan) agar perbedaan kedua model terlihat.", x, y + 8, w, 22, 8)

y = L.ATAS + TP + 2
L.teks("KETERANGAN PANEL B: TINGGI PERMUKAAN (DSM)", x, y, w, 4, 8, True)
L.daftar(x + 1, y + 6, 40, [(c, n + " m") for _, c, n in DSM], 7)
L.tabel(x + 46, y + 5.5, [("Ringkasan seluruh raster DSM", w - 46 - 28, "kiri"), ("Nilai", 28, "kanan")],
        [["Jumlah sel valid", angka(int(S["n_valid_pixels"]))], ["Ukuran sel", f"{S['resolution_m']} m"],
         ["Terendah", angka(float(S["min_m"]), 2) + " m"], ["Tertinggi", angka(float(S["max_m"]), 2) + " m"],
         ["Rata-rata", angka(float(S["mean_m"]), 2) + " m"]], 7.6)
y += 59
L.garis(XT, y, L.xk, y); y += 2.5
L.teks("PERBANDINGAN MODEL DATA PADA PETA INI", x, y, w, 4, 8, True)
k = (w - 28) / 2
y = L.tabel(x, y + 5.5, [("Aspek", 28, "kiri"), ("Vektor (panel A)", k, "kiri"), ("Raster (panel B)", k, "kiri")],
            [["Satuan data", "Objek: titik, garis, bidang", "Sel berukuran 30 m × 30 m"], ["Isi", "4 titik beratribut nama", "2.050 sel bernilai tinggi"],
             ["Posisi", "Koordinat tiap objek", "Baris dan kolom sel"], ["Kegunaan", "Lokasi dan identitas objek", "Permukaan yang sinambung"]], 8)

L.judul(JUDUL, "Kota Semarang, Provinsi Jawa Tengah, 2026", "Peta 2.8", 31)
L.skala(peta[0], SKALA, 0.1, 5, ["Kedua panel memakai skala dan cakupan yang sama.", "Proyeksi: Transverse Mercator, UTM Zona 49 Selatan",
        "Datum: WGS 84 (EPSG:32749)", "Grid: UTM 250 m (garis) dan geografis 15″ (tik biru)", "Arah utara: utara grid UTM"], 44)
L.diagram(94, nas, reg, ne, (110.0, -7.35, 110.95, -6.75), peta[0])
L.uraian("SUMBER DATA", 55, [
    "1. Titik: koordinat Wikidata (Gereja Blenduk, Gedung Marba, Stasiun Tawang) dan penelitian Undip (Museum Kota Lama).",
    "2. DSM: Copernicus GLO-30. Produced using Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018 "
    "provided under COPERNICUS by the European Union and ESA; all rights reserved.",
    "3. Jalan, rel, perairan, bangunan: © kontributor OpenStreetMap (ODbL), data 22 Desember 2026. Kelas jalan disetarakan dari OSM.",
    f"4. {BATAS_BIG}. {AKSES}", "5. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 8)
L.uraian("CATATAN", L.BAWAH - L.y, [
    "• Titik bersifat indikatif: bukan pengukuran lapangan, batas bangunan, atau pintu masuk.",
    "• DSM adalah tinggi permukaan termasuk bangunan dan vegetasi, bukan tinggi bangunan.",
    "• Peta tidak menunjukkan zona bencana dan bukan rujukan resmi batas wilayah.", TATA], 8, True)
L.simpan(os.path.join(PROYEK, "Kota-Lama-SNI.qgz"), os.path.join(KELUAR, "Kota-Lama-Layout"))
print("skala:", [m.scale() for m in peta], kelas_jalan); sys.stdout.flush(); os._exit(0)
