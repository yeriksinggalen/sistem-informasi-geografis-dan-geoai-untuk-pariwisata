"""Bab 9.8 - Deteksi bangunan di sekitar kawasan Malioboro (A3, 1:12.500 dengan perbesaran 1:5.000)."""
import collections, csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *

JUDUL = "Deteksi Bangunan di Sekitar Kawasan Malioboro"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 09", "Subbab 9.8", 32749, JUDUL)
OSM, RBI, SKALA, BESAR = os.path.join(D, "Malioboro-OSM.gpkg"), os.path.join(D, "Malioboro-RBI.gpkg"), 12500, 5000
P, Q = Qgis.LabelPlacement, Qgis.LabelQuadrantPosition
geojson = lambda f, n: QgsVectorLayer(os.path.join(D, f), n, "ogr")

# --- angka lembar = CSV = JSON = poligon
R = json.load(open(os.path.join(D, "Summary.json")))
C = {b["Kelas luas tapak bangunan"]: int(b["Jumlah"]) for b in csv.DictReader(open(os.path.join(D, "Summary.csv"), encoding="utf-8-sig"))}
bangunan = geojson("Building-Footprints.geojson", "Bangunan menurut luas tapak")
data = [(f["kelas"], f["area_m2"]) for f in bangunan.getFeatures()]
assert collections.Counter(k for k, _ in data) == C == R["counts_by_area_class"] and len(data) == R["n_selected"]
assert abs(sum(a for _, a in data) - R["total_footprint_m2_unclipped"]) < 1
for k, a in data:
    assert k == ("Luasan < 50 m²" if a < 50 else "50–200 m²" if a <= 200 else "> 200 m²")
KELAS = [("Luasan < 50 m²", "< 50 m²", "#e0480b"), ("50–200 m²", "50–200 m²", "#14877a"), ("> 200 m²", "> 200 m²", "#b9abd6")]
bangunan.setRenderer(QgsCategorizedSymbolRenderer("kelas", [QgsRendererCategory(k, bidang(w, "#ffffff", 0.04), n) for k, n, w in KELAS]))

roi = geojson("ROI.geojson", "Jendela analisis"); roi.setRenderer(QgsSingleSymbolRenderer(tepi("#c8102e", 0.5, "3;1.2")))
kotak = QgsCoordinateTransform(roi.crs(), crs, p).transformBoundingBox(roi.extent())
W, H = 196, 257
cakupan = cakupan_pas(kotak.center(), W, H, SKALA); assert cakupan.contains(kotak)

titik = geojson("Penanda-Wisata.geojson", "Penanda wisata")
titik.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({"name": "circle", "color": "#c8102e", "outline_color": "#ffffff", "outline_width": "0.45", "size": "4.4"})))
labeli(titik, "\"id\"", fmt(8, True, warna="#ffffff"), P.OverPoint, 10, z=9, semua=True, kuadran=Q.Over)

KELAS_JLN = [("Jalan Arteri", "Jalan arteri", "#f6cf65", "#7a5a12", 1.6, 0.16, 3), ("Jalan Kolektor", "Jalan kolektor", "#ffffff", "#6f6f6f", 1.0, 0.14, 2), ("Jalan Lokal", "Jalan lokal", "#ffffff", "#a3a3a3", 0.45, 0.1, 1)]
jalan = vektor(OSM, "jalan", "Jalan")
akar = QgsRuleBasedRenderer.Rule(None)
for remark, n, isi, warna, lebar, t, tk in KELAS_JLN:
    akar.appendChild(QgsRuleBasedRenderer.Rule(jalan_simbol(isi, lebar, warna, t, tk), 0, 0, f"\"REMARK\"='{remark}'", n))
r = QgsRuleBasedRenderer(akar); r.setUsingSymbolLevels(True); jalan.setRenderer(r)
def nama_jalan(judul, saring, format_, z, ulang):
    v = vektor(OSM, "jalan", judul, saring); v.setRenderer(QgsNullSymbolRenderer())
    labeli(v, "\"NAMOBJ\"", format_, P.Curved, 6, 0, z=z, ulang=ulang)
    s = v.labeling().settings(); ls = s.lineSettings()
    ls.setMergeLines(True); ls.setPlacementFlags(Qgis.LabelLinePlacementFlags(Qgis.LabelLinePlacementFlag.OnLine)); s.setLineSettings(ls)
    v.setLabeling(QgsVectorLayerSimpleLabeling(s)); return v
UTAMA = nama_jalan("Nama Jalan Malioboro", "\"NAMOBJ\"='Jalan Malioboro'", fmt(9, True, warna="#8c0d20", halo=0.9), 8, 150)
NAMA = nama_jalan("Nama jalan", "\"REMARK\" IN ('Jalan Arteri','Jalan Kolektor') AND \"NAMOBJ\" NOT IN ('Jalan Malioboro','Jalan P. Mangkubumi','Jalan Pangeran Mangkubumi','Jalan Re. Martadinata')",
                  fmt(7, warna="#1a1a1a", halo=0.7), 5, 110)
rel = vektor(OSM, "kereta", "Jalan kereta api"); rel.setRenderer(QgsSingleSymbolRenderer(rel_simbol(0.8)))
sungai = vektor(OSM, "sungai_garis", "Sungai", "\"REMARK\"='river'"); sungai.setRenderer(QgsSingleSymbolRenderer(garis(AIR_GARIS, 0.8)))
labeli(sungai, "CASE WHEN \"NAMOBJ\" ILIKE '%winongo%' THEN 'Kali Winongo' WHEN \"NAMOBJ\" ILIKE '%code%' THEN 'Kali Code' END",
       fmt(9, False, True, AIR_TEKS, SERIF, 0.8), P.Curved, 8, 0.6, z=7, ulang=130)
batas = layer_batas(RBI, cakupan, crs, (2, 3), halo=True)
kec = nama_layer(RBI, "area_kec", "Nama kecamatan", "upper(\"NAMOBJ\")", fmt(9, True, warna="#4a4a4a", halo=1.0), prioritas=9)
nas, reg, ne = layer_inset("Daerah Istimewa Yogyakarta", "Kota Yogyakarta")
peta_dasar = [batas, rel, bangunan, jalan, sungai]
lapis = [titik, UTAMA, kec, NAMA, roi] + peta_dasar
p.addMapLayers(lapis + [nas, reg, ne])

L = Lembar(p, "Deteksi Bangunan Sekitar Malioboro (A3)")
X = L.KIRI + 8.5
L.teks("PETA UTAMA, SKALA 1:12.500", X, L.ATAS + 1.3, W, 4.5, 9, True)
m = L.peta(X, L.ATAS + 12.5, W, H, lapis, cakupan, SKALA, crs, "#f4f1e8", "Peta utama")
L.grid(m, 500, 0.5)
XT = X + W + 8.5
L.garis(XT, L.ATAS, XT, L.BAWAH)
x, w = XT + 3.5, L.xk - XT - 7

y = L.ATAS + 2
L.teks("JUMLAH BANGUNAN MENURUT LUAS TAPAK", x, y, w, 4, 8, True)
y = L.tabel(x, y + 5.5, [("Kelas luas tapak", 40, "kiri"), ("Jumlah", 22, "kanan"), ("Bagian", w - 62, "kanan")],
            [[n, angka(C[k]), angka(C[k] / len(data) * 100, 1) + "%"] for k, n, _ in KELAS] + [["Jumlah", angka(len(data)), "100%"]], 5.6,
            contoh=[c for *_, c in KELAS], total=True)
L.teks(f"Luas tapak total {angka(R['total_footprint_m2_unclipped'] / 1e6, 3)} km² (poligon utuh); jendela analisis {angka(R['roi_area_km2'], 3)} km².", x, y + 1.5, w, 4, 7.5)
y += 8; L.garis(XT, y, L.xk, y)
L.teks("LEGENDA", x, y + 2, w, 4, 8, True)
L.legenda(x, y + 5, 42, [("Perhubungan", [jalan, rel]), ("Perairan", [sungai])])
L.legenda(x + 42, y + 5, 45, [("Tema", [titik]), ("Batas", [batas])])
L.legenda(x + 42, y + 30, 45, [(None, [roi])])
y += 47
for i, f in enumerate(sorted(titik.getFeatures(), key=lambda f: f["id"])):
    L.teks(f["id"], x, y + i * 4, 4, 4, 7.5, True); L.teks(f["nama"], x + 5, y + i * 4, w - 5, 4, 7.5)
y += 11; L.garis(XT, y, L.xk, y)
L.teks("PERBESARAN JALAN MALIOBORO, SKALA 1:5.000", x, y + 2, w, 4, 8, True)
yb = y + 8; hb, wb = L.BAWAH - 9 - yb, w - 8
pusat = QgsCoordinateTransform(QgsCoordinateReferenceSystem.fromEpsgId(4326), crs, p).transform(QgsPointXY(110.36575, -7.79655))
b = L.peta(x + 8, yb, wb, hb, lapis, cakupan_pas(pusat, wb, hb, BESAR), BESAR, crs, "#f4f1e8", "Perbesaran 1:5.000")
L.grid(b, 100, 0.25, sisi=("kiri", "bawah"))
o = QgsLayoutItemMapOverview("Cakupan perbesaran", m); m.overviews().addOverview(o); o.setLinkedMap(b); o.setFrameSymbol(tepi("#111111", 0.5))

L.judul(JUDUL, "Kota Yogyakarta, Daerah Istimewa Yogyakarta, 2026", "Peta 9.8", 32)
L.skala(m, SKALA, 0.25, 3, ["Perbesaran memakai skala 1:5.000 (kotak hitam pada peta utama).", "Proyeksi: Transverse Mercator, UTM Zona 49 Selatan",
        "Datum: WGS 84 (EPSG:32749)", "Grid utama: UTM 500 m dan geografis 30″; perbesaran: 100 m", "Arah utara: utara grid UTM"], 44)
L.diagram(86, nas, reg, ne, (109.95, -8.25, 110.9, -7.5), m)
L.uraian("SUMBER DATA", 55, [
    "1. Bangunan: Microsoft Global ML Building Footprints, arsip 3 Februari 2026 (CDLA Permissive 2.0).",
    "2. Jalan, rel, sungai: © kontributor OpenStreetMap (ODbL), data 22 Desember 2026. Kelas jalan disetarakan dari OSM.",
    f"3. {BATAS_BIG}. {AKSES}", "4. Penanda: UNESCO World Heritage 1671 dan Wikidata Q126126116.", "5. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 7.5)
L.uraian("CATATAN", L.BAWAH - L.y, [
    "• Bangunan adalah hasil deteksi model Microsoft, bukan inventaris lapangan. Tanggal citra setempat tidak diketahui dan akurasinya belum diuji.",
    "• Hanya bangunan yang titik tengahnya berada di dalam jendela analisis yang dipetakan.",
    "• Warna menunjukkan luas tapak, bukan fungsi bangunan.", "• Jendela analisis bukan batas administrasi; peta bukan rujukan resmi batas wilayah.", TATA], 7.5, True)
L.simpan(os.path.join(PROYEK, "Malioboro-SNI.qgz"), os.path.join(KELUAR, "Layout"))
print("skala:", m.scale(), b.scale()); sys.stdout.flush(); os._exit(0)
