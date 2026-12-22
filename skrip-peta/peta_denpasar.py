"""Bab 6.8 - Konsentrasi daya tarik wisata di Kota Denpasar (A3, dua panel, 1:100.000)."""
import collections, csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *
from osgeo import gdal
import numpy as np
gdal.UseExceptions()

JUDUL = "Konsentrasi Daya Tarik Wisata di Kota Denpasar, Bali"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 06", "Subbab 6.8", 32750, JUDUL)
DATA, RBI, SKALA = os.path.join(D, "Denpasar.gpkg"), os.path.join(D, "Denpasar-RBI.gpkg"), 100000
P, Q = Qgis.LabelPlacement, Qgis.LabelQuadrantPosition
R = json.load(open(os.path.join(D, "Ringkasan.json")))
K = list(csv.DictReader(open(os.path.join(D, "Ringkasan-kecamatan.csv"))))
T = list(csv.DictReader(open(os.path.join(D, "DTW-53-titik.csv"), encoding="utf-8-sig")))
rapi = lambda t: re.sub(r"\s+", " ", t).strip().replace("( ", "(").replace(" )", ")")

# --- angka lembar = CSV = JSON = GeoPackage = raster KDE
dtw = vektor(DATA, "dtw", "Daya tarik wisata (DTW)")
hit = collections.Counter(f["kecamatan"] for f in dtw.getFeatures() if f["inside"])
assert len(T) == R["n_source"] == dtw.featureCount() and sum(hit.values()) == R["n_inside"]
for b in K:
    assert int(b["jumlah_dtw"]) == hit[b["kecamatan"]] == R["district_counts"][b["kecamatan"]]
    assert abs(int(b["jumlah_dtw"]) / float(b["luas_planar_km2"]) - float(b["dtw_per_km2"])) < 1e-4
assert abs(sum(float(b["luas_planar_km2"]) for b in K) - R["city_area_planar_km2"]) < 1e-3
luar = [t for t in T if t["inside_city"] == "0"]
assert [rapi(t["nama"]) for t in luar] == [rapi(n) for n in R["outside"]]

# --- salinan KDE untuk tampilan: sel tepi diperpanjang, dihaluskan ke 25 m, dipotong batas kota
ASLI, HALUS = os.path.join(D, "Denpasar-KDE.tif"), os.path.join(PROYEK, "Denpasar-KDE-tampilan.tif")
s = gdal.Open(ASLI); a = s.ReadAsArray(); assert abs(a.max() - R["max_density_points_per_km2"]) < 1e-6
isi_ = np.pad(np.where(a == s.GetRasterBand(1).GetNoDataValue(), np.nan, a).astype(float), 4, constant_values=np.nan)
for _ in range(4):  # perpanjang ke luar batas dengan rata-rata tetangga; sel asli tidak berubah
    q = np.pad(isi_, 1, constant_values=np.nan)
    tt = np.stack([q[1 + i:q.shape[0] - 1 + i, 1 + j:q.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    n_ = np.isfinite(tt).sum(0); isi_ = np.where(np.isfinite(isi_), isi_, np.where(n_ > 0, np.nansum(tt, 0) / np.maximum(n_, 1), np.nan))
isi_ = np.nan_to_num(isi_)
g = s.GetGeoTransform(); t = gdal.GetDriverByName("MEM").Create("", isi_.shape[1], isi_.shape[0], 1, gdal.GDT_Float32)
t.SetGeoTransform((g[0] - 4 * g[1], g[1], 0, g[3] - 4 * g[5], 0, g[5])); t.SetProjection(s.GetProjection()); t.GetRasterBand(1).WriteArray(isi_)
t = gdal.Warp("", t, format="MEM", xRes=25, yRes=25, resampleAlg="bilinear")
ds = gdal.Warp(HALUS, t, dstNodata=-9999, cutlineDSName=DATA, cutlineLayer="kota"); ds = None
kde = raster(HALUS, "Kepadatan DTW (tampilan)")
KDE = [(0.1, "#fffbe6", "≤ 0,10"), (0.25, "#fdeeb0", ">0,10–0,25"), (0.5, "#fccf75", ">0,25–0,50"), (0.75, "#f79c4b", ">0,50–0,75"),
       (1.0, "#e2603a", ">0,75–1,00"), (1.25, "#b22b3b", ">1,00–1,25"), (None, "#6b1140", f">1,25 (maks. {angka(R['max_density_points_per_km2'], 3)})")]
kelas_nilai(kde, KDE)

W, H = 136, 204
kota = vektor(DATA, "kota", "Batas Kota Denpasar (RTRW)")
cakupan = cakupan_pas(kota.extent().center(), W, H, SKALA)

# --- tema dan peta dasar
dalam = lambda ukuran: QgsMarkerSymbol.createSimple({"name": "circle", "color": "#123f6d", "outline_color": "#ffffff", "outline_width": "0.25", "size": str(ukuran)})
akar = QgsRuleBasedRenderer.Rule(None)
akar.appendChild(QgsRuleBasedRenderer.Rule(dalam(2.1), 0, 0, "\"inside\"=1", "DTW di dalam batas kota"))
akar.appendChild(QgsRuleBasedRenderer.Rule(QgsMarkerSymbol.createSimple({"name": "diamond", "color": "#ffd400", "outline_color": "#000000", "outline_width": "0.35", "size": "3.2"}),
                                           0, 0, "\"inside\"=0", "DTW di luar batas kota"))
dtw.setRenderer(QgsRuleBasedRenderer(akar))
labeli(dtw, "\"no\"", fmt(7, True, warna="#0b2744", halo=0.45), P.AroundPoint, 10, 0.5, z=9, semua=True)
GESER = {"44": (-1.9, -1.4), "19": (-0.2, -4.4), "43": (1.7, -2.3), "49": (-0.4, -3.2), "35": (2.0, -1.8), "28": (1.9, 1.5), "39": (-1.0, 1.9)}  # mm, pusat kota
s = dtw.labeling().settings()
for prop, fungsi, i in ((QgsPalLayerSettings.Property.PositionX, "$x", 0), (QgsPalLayerSettings.Property.PositionY, "$y", 1)):
    s.dataDefinedProperties().setProperty(prop, QgsProperty.fromExpression(
        "CASE " + " ".join(f"WHEN \"no\"='{n}' THEN {fungsi}+({g_[i] * SKALA / 1000})" for n, g_ in GESER.items()) + " END"))
s.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.Hali, QgsProperty.fromExpression("'Center'"))
s.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.Vali, QgsProperty.fromExpression("'Half'"))
garis_tunjuk = QgsSimpleLineCallout(); garis_tunjuk.setEnabled(True); garis_tunjuk.setLineSymbol(garis("#0b2744", 0.15))
garis_tunjuk.setMinimumLength(1.6); garis_tunjuk.setMinimumLengthUnit(MM); s.setCallout(garis_tunjuk)
dtw.setLabeling(QgsVectorLayerSimpleLabeling(s))
titik = vektor(DATA, "dtw", "DTW (panel B)")
r = dtw.renderer().clone(); r.rootRule().children()[0].setSymbol(dalam(1.5)); titik.setRenderer(r)
kota.setRenderer(QgsSingleSymbolRenderer(tepi("#1a1a1a", 0.6)))
kec = vektor(DATA, "kecamatan", "Batas kecamatan (RTRW)"); kec.setRenderer(QgsSingleSymbolRenderer(tepi("#3a3a3a", 0.4, "2.4;1;0.5;1")))
labeli(kec, "upper(\"nama\")", fmt(8.5, True, warna="#444444", halo=0.8), P.Horizontal, 5)
isi = vektor(DATA, "kota", "Wilayah kota"); isi.setRenderer(QgsSingleSymbolRenderer(bidang("#ffffff")))
darat = vektor(RBI, "area_kec", "Daratan sekitar", "\"NAMOBJ\" NOT LIKE 'Denpasar%'"); darat.setRenderer(QgsSingleSymbolRenderer(bidang("#ece8dc", "#a9a493", 0.12)))
labeli(darat, "\"NAMOBJ\"", fmt(8.5, True, warna="#77715f", halo=0.7), P.Horizontal, 3)
darat2 = vektor(RBI, "area_kec", "Daratan dasar", "\"NAMOBJ\" LIKE 'Denpasar%'"); darat2.setRenderer(QgsSingleSymbolRenderer(bidang("#ece8dc")))
jalan, kelas_jalan = layer_jalan(RBI, cakupan, crs, 0.6, tanpa=("Jalan setapak", "Jalan lain", "Jalan lokal"))
sungai = vektor(RBI, "sungai_garis", "Sungai", "\"REMARK\"<>'Alur Sungai'"); sungai.setRenderer(QgsSingleSymbolRenderer(garis(AIR_GARIS, 0.18)))
laut = nama_layer(RBI, "toponim", "Nama perairan", "title(\"NAMOBJ\")", fmt(10, False, True, AIR_TEKS, SERIF, 0.6),
                  "gid IN (SELECT min(gid) FROM toponim WHERE NAMOBJ IN ('SELAT BADUNG','TELUK BENOA') GROUP BY NAMOBJ)", P.OverPoint, 6)
s = laut.labeling().settings(); s.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.Show, QgsProperty.fromExpression("\"NAMOBJ\"='SELAT BADUNG'"))
laut.setLabeling(QgsVectorLayerSimpleLabeling(s)); posisi_label(laut, 309400, 9033300, 32750)
nas, reg, ne = layer_inset("Bali", "Kota Denpasar")
bawah = [sungai, isi, darat, darat2]
p.addMapLayers([dtw, titik, kota, kec, laut, jalan, kde] + bawah + [nas, reg, ne])

L = Lembar(p, "Konsentrasi Daya Tarik Wisata Denpasar (A3)")
peta, LP = [], 153.5
for i, (j, lay) in enumerate([("A.  SEBARAN TITIK DAYA TARIK WISATA (DTW)", [dtw, kota, kec, laut, jalan] + bawah),
                              ("B.  KEPADATAN DTW (KDE, LEBAR PITA 1 km)", [titik, kota, kec, laut, jalan, sungai, kde, isi, darat, darat2])]):
    xp = L.KIRI + i * LP + 8.75
    L.teks(j, xp, L.ATAS + 1.3, W, 4.5, 9, True)
    m = L.peta(xp, L.ATAS + 12.5, W, H, lay, cakupan, SKALA, crs, AIR, f"Panel {'AB'[i]}")
    L.grid(m, 2000, 2); peta.append(m)
yb = L.ATAS + 12.5 + H + 7
L.garis(L.KIRI, yb, L.xk, yb); L.garis(L.KIRI + LP, L.ATAS, L.KIRI + LP, yb)

y = yb + 2
L.teks("DAFTAR DAYA TARIK WISATA (NOMOR SESUAI PANEL A)", L.KIRI + 3, y, 150, 4, 8, True)
xx = L.KIRI + 3
for kol, lebar in enumerate((45, 46, 48, 65)):
    for i, b in enumerate(T[kol * 14:kol * 14 + 14]):
        yy = y + 5 + i * 3.35
        L.teks(b["No"], xx, yy, 4.5, 3.3, 7, True, "kanan"); L.teks(rapi(b["nama"]), xx + 6, yy, lebar - 6, 3.3, 7)
    xx += lebar
xt = L.KIRI + 210
L.garis(xt, yb, xt, L.BAWAH)
L.teks("JUMLAH DAN KEPADATAN MENURUT KECAMATAN", xt + 3, y, 94, 4, 8, True)
L.tabel(xt + 3, y + 5.5, [("Kecamatan", 34, "kiri"), ("Luas (km²)", 19, "kanan"), ("Jumlah", 16, "kanan"), ("DTW per km²", 22, "kanan")],
        [[b["kecamatan"], angka(float(b["luas_planar_km2"]), 2), b["jumlah_dtw"], angka(float(b["dtw_per_km2"]), 2)] for b in K]
        + [["Kota Denpasar", angka(R["city_area_planar_km2"], 2), str(R["n_inside"]), "–"]], 5.8, total=True)
L.teks(f"Tercatat {R['n_source']} DTW; 1 titik (No. {luar[0]['No']}) berada di luar batas RTRW, tidak dihitung.", xt + 3, y + 42, 92, 7, 7)

L.judul(JUDUL, "Data penetapan DTW 2020, batas RTRW 2022", "Peta 6.8", 32)
L.skala(peta[0], SKALA, 1, 5, ["Kedua panel memakai skala dan cakupan yang sama.", "Proyeksi: Transverse Mercator, UTM Zona 50 Selatan",
        "Datum: WGS 84 (EPSG:32750)", "Grid: UTM 2.000 m (garis) dan geografis 2′ (tik biru)", "Arah utara: utara grid UTM"], 43)
x, y, w = L.blok(56, "LEGENDA")
L.legenda(x, y - 2, 46, [("Tema", [dtw]), ("Batas", [kota, kec]), ("Peta dasar", [jalan, sungai])])
L.teks("Kepadatan (titik/km²), panel B", x + 48, y + 0.4, 42, 4, 7.5, True)
L.daftar(x + 48, y + 5, 42, [(c, n) for _, c, n in KDE], 4.9)
L.diagram(72, nas, reg, ne, (114.4, -8.9, 115.75, -8.05), peta[0])
L.uraian("SUMBER DATA", 34, [
    "1. Titik DTW: Satu Data Denpasar, Keputusan Wali Kota No. 188.45/966/HK/2020. Batas kota dan kecamatan: RTRW Kota Denpasar, Satu Data Denpasar.",
    f"2. Jalan, sungai, toponim: {BIG25}. Wilayah sekitar: BIG, edisi Juni 2026. {AKSES}", "3. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 7.2)
L.uraian("CATATAN", L.BAWAH - L.y, [
    "• KDE Gaussian pada sel 250 m tanpa koreksi tepi. Panel B dihaluskan hanya untuk tampilan; nilai analisis tetap pada sel 250 m.",
    "• Kepadatan titik bukan jumlah kunjungan, kapasitas, atau pendapatan.",
    "• Bukan rujukan resmi batas wilayah.", TATA], 7.2, True)
L.simpan(os.path.join(PROYEK, "Denpasar-SNI.qgz"), os.path.join(KELUAR, "Denpasar-Layout"))
print("skala:", [m.scale() for m in peta], kelas_jalan); sys.stdout.flush(); os._exit(0)
