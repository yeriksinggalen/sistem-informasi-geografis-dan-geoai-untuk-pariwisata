"""Bab 11.8 - Rute pejalan kaki stasiun ke museum di Jakarta dan Semarang (A3, dua panel, 1:4.000)."""
import csv, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *

JUDUL = "Rute Pejalan Kaki dari Stasiun ke Museum"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 11", "Subbab 11.8", 32749, JUDUL)
SKALA, P = 4000, Qgis.LabelPlacement
T = {b["city"]: b for b in csv.DictReader(open(os.path.join(D, "Ringkasan.csv"), encoding="utf-8-sig"))}
KOTA = [("Jakarta", 32748, os.path.join(D, "Jakarta-OSM.gpkg"), os.path.join(D, "Jakarta-RBI.gpkg"), "Stasiun Jakarta Kota", "Museum Wayang",
         ["Museum Bank Mandiri", "Toko Merah", "Pos Indonesia", "Gedung Escompto"], ["Taman Fatahillah"], ("bawah", "kiri")),
        ("Semarang", 32749, os.path.join(D, "..", "..", "BAB 02", "Subbab 2.8", "Kota-Lama-OSM.gpkg"), os.path.join(D, "..", "..", "BAB 02", "Subbab 2.8", "Kota-Lama-RBI.gpkg"),
         "Stasiun Tawang", "Museum Kota Lama", ["GPIB Immanuel", "Gedung MARBA", "Gereja St. Yusup", "Semarang Contemporary Art"], [], ("bawah kanan", "bawah kiri"))]
assert T["Semarang"]["origin"] == "Stasiun Tawang" and T["Jakarta"]["origin"] == "Stasiun Jakarta Kota"


def jarak(a, b):
    r = math.radians
    h = math.sin(r(b[1] - a[1]) / 2) ** 2 + math.cos(r(a[1])) * math.cos(r(b[1])) * math.sin(r(b[0] - a[0]) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


LEMBUT = {"Jalan arteri": ("#f6cf65", 1.9, "#7a5a12", 0.2, 3), "Jalan kolektor": ("#ffffff", 1.4, "#6f6f6f", 0.2, 2), "Jalan lokal": ("#ffffff", 0.7, "#8a8a8a", 0.16, 1)}
W, H = 136, 186
panel = []
for kota, epsg, osm, rbi, asal, tujuan, gedung, taman, sisi in KOTA:
    c, k = QgsCoordinateReferenceSystem.fromEpsgId(epsg), kota.lower()
    rute = QgsVectorLayer(os.path.join(D, f"{k}-route.geojson"), "Rute hasil model Valhalla", "ogr")
    titik = QgsVectorLayer(os.path.join(D, f"{k}-markers.geojson"), "Penanda stasiun dan museum", "ogr")
    fr = list(rute.getFeatures()); gr = QgsGeometry(fr[0].geometry()); gr.convertToSingleType()
    garis_ = [(q.x(), q.y()) for q in gr.asPolyline()]
    tt = {f["label"]: (f.geometry().asPoint().x(), f.geometry().asPoint().y()) for f in titik.getFeatures()}
    b, prop = T[kota], fr[0]["distance_km"]
    # jarak = CSV = GeoJSON; selisih penanda ke ujung rute dihitung ulang
    assert abs(prop - float(b["modeled_network_km"])) < 1e-9
    assert abs(sum(jarak(a, z) for a, z in zip(garis_, garis_[1:])) / 1000 - prop) < 0.002
    assert abs(jarak(tt["A"], garis_[0]) - float(b["origin_to_model_start_m"])) < 0.05
    assert abs(jarak(tt["B"], garis_[-1]) - float(b["destination_to_model_end_m"])) < 0.05
    s = garis("#ffffff", 2.4); s.appendSymbolLayer(garis("#c8102e", 1.3).takeSymbolLayer(0)); rute.setRenderer(QgsSingleSymbolRenderer(s))
    hubung = titik.clone(); hubung.setName("Selisih penanda ke ujung rute")
    g = QgsGeometryGeneratorSymbolLayer.create({"geometryModifier": f"make_line($geometry, if(\"label\"='A', make_point({garis_[0][0]},{garis_[0][1]}), make_point({garis_[-1][0]},{garis_[-1][1]})))", "SymbolType": "Line"})
    g.setSubSymbol(garis("#c8102e", 0.45, "1.1;0.8")); s = QgsMarkerSymbol(); s.changeSymbolLayer(0, g); hubung.setRenderer(QgsSingleSymbolRenderer(s))
    akar = QgsRuleBasedRenderer.Rule(None)
    for lab, n, bentuk, isi in (("A", "Penanda stasiun (asal)", "circle", "#0b5d3b"), ("B", "Penanda museum (tujuan)", "square", "#1f3f8f")):
        akar.appendChild(QgsRuleBasedRenderer.Rule(QgsMarkerSymbol.createSimple({"name": bentuk, "color": isi, "outline_color": "#ffffff", "outline_width": "0.5", "size": "4"}), 0, 0, f"\"label\"='{lab}'", n))
    titik.setRenderer(QgsRuleBasedRenderer(akar))
    labeli(titik, f"if(\"label\"='A','{asal}','{tujuan}')", fmt(10, True, warna="#111111", halo=1), P.OverPoint, 10, z=9, semua=True)
    s = titik.labeling().settings(); s.offsetUnits = MM
    Q = {"kiri": (3, "'-3,0'"), "bawah": (7, "'0,2.6'"), "bawah kanan": (8, "'-2,2.6'"), "bawah kiri": (6, "'2,2.6'")}
    for prop_, i in ((QgsPalLayerSettings.Property.OffsetQuad, 0), (QgsPalLayerSettings.Property.OffsetXY, 1)):
        s.dataDefinedProperties().setProperty(prop_, QgsProperty.fromExpression(f"if(\"label\"='A',{Q[sisi[0]][i]},{Q[sisi[1]][i]})"))
    titik.setLabeling(QgsVectorLayerSimpleLabeling(s))
    tr = QgsCoordinateTransform(QgsCoordinateReferenceSystem.fromEpsgId(4326), c, p)
    kot = tr.transformBoundingBox(rute.extent()); kot.combineExtentWith(tr.transformBoundingBox(titik.extent()))
    cakupan = cakupan_pas(kot.center(), W, H, SKALA); assert cakupan.contains(kot.buffered(40))
    bangunan = vektor(osm, "bangunan", "Bangunan"); bangunan.setRenderer(QgsSingleSymbolRenderer(bidang("#e3d3bf", "#b59f86", 0.08)))
    daftar = ",".join(f"'{n}'" for n in gedung)
    nama = nama_layer(osm, "bangunan", "Nama bangunan", "\"NAMOBJ\"", fmt(7.5, warna="#5b3a1e", halo=0.7), f"NAMOBJ IN ({daftar})", prioritas=7)
    air = vektor(osm, "air_area", "Badan air"); air.setRenderer(QgsSingleSymbolRenderer(bidang("#b9dcf0", AIR_GARIS, 0.15)))
    labeli(air, "\"NAMOBJ\"", fmt(8, False, True, AIR_TEKS, SERIF, 0.6), P.Horizontal, 6)
    sungai = vektor(osm, "sungai_garis", "Sungai/saluran"); sungai.setRenderer(QgsSingleSymbolRenderer(garis(AIR_GARIS, 0.5)))
    labeli(sungai, "\"NAMOBJ\"", fmt(8.5, False, True, AIR_TEKS, SERIF, 0.6), P.Curved, 6, 0.6, ulang=150)
    rel = vektor(osm, "kereta", "Jalan kereta api"); rel.setRenderer(QgsSingleSymbolRenderer(rel_simbol(0.8)))
    jalan, kj = layer_jalan(osm, cakupan, c, 1.9)
    for r_ in jalan.renderer().rootRule().children():  # warna lembut agar rute merah menonjol
        if r_.label() in LEMBUT: r_.setSymbol(jalan_simbol(*LEMBUT[r_.label()]))
    labeli(jalan, "CASE WHEN \"REMARK\" NOT IN ('Jalan Lain') AND \"NAMOBJ\"<>'Taman Bubakan' THEN \"NAMOBJ\" END", fmt(7, warna="#222222", halo=0.55), P.Curved, 5, 0.3, ulang=90)
    batas = layer_batas(rbi, cakupan, c, tingkat=(1, 2, 3))
    lay = [titik, hubung, rute, nama, batas, jalan, rel, sungai, air, bangunan]
    p.addMapLayers(lay); panel.append((kota, c, cakupan, lay, kj, asal, tujuan))
nas, reg, ne = layer_inset(("Jawa Tengah", "Daerah Khusus Ibukota Jakarta"), ("Kota Semarang", "Kota Administrasi Jakarta Barat"))
p.addMapLayers([nas, reg, ne])

L = Lembar(p, "Rute Pejalan Kaki Jakarta dan Semarang (A3)")
peta, LP = [], (L.xk - L.KIRI) / 2
for i, (kota, c, cakupan, lay, *_r) in enumerate(panel):
    x0 = L.KIRI + i * LP + 8.7
    L.teks(f"{'AB'[i]}.  {['JAKARTA: STASIUN JAKARTA KOTA – MUSEUM WAYANG', 'SEMARANG: STASIUN TAWANG – MUSEUM KOTA LAMA'][i]}", x0, L.ATAS + 1.3, W, 4.5, 9, True)
    m = L.peta(x0, L.ATAS + 12.5, W, H, lay, cakupan, SKALA, c, "#f7f5ee", f"Panel {'AB'[i]}")
    L.grid(m, 100, 0.25); peta.append(m)
yb = L.ATAS + 12.5 + H + 7.5
L.garis(L.KIRI + LP, L.ATAS, L.KIRI + LP, yb); L.garis(L.KIRI, yb, L.xk, yb)
y, x = yb + 2, L.KIRI + 3
L.teks("HASIL MODEL RUTE", x, y, 200, 4, 8, True)
f = lambda k, kol, d: angka(float(T[k][kol]), d)
L.tabel(x, y + 5.5, [("Besaran", 77, "kiri"), ("Jakarta (panel A)", 48, "kanan"), ("Semarang (panel B)", 48, "kanan")], [
    ["Asal", T["Jakarta"]["origin"], T["Semarang"]["origin"]], ["Tujuan", T["Jakarta"]["destination"], T["Semarang"]["destination"]],
    ["Jarak rute model", f("Jakarta", "modeled_network_km", 3) + " km", f("Semarang", "modeled_network_km", 3) + " km"],
    ["Waktu tempuh model"] + [f"{f(k, 'modeled_time_s', 0)} detik ({angka(float(T[k]['modeled_time_s']) / 60, 1)} menit)" for k in ("Jakarta", "Semarang")],
    ["Selisih penanda stasiun ke awal rute", f("Jakarta", "origin_to_model_start_m", 1) + " m", f("Semarang", "origin_to_model_start_m", 1) + " m"],
    ["Selisih penanda museum ke akhir rute", f("Jakarta", "destination_to_model_end_m", 1) + " m", f("Semarang", "destination_to_model_end_m", 1) + " m"]], 6.2)
L.teks("Selisih penanda ke ujung rute tidak ditambahkan ke jarak rute.", x, y + 50.5, 170, 4, 7.5)
xl = x + 180; L.garis(xl - 3.5, yb, xl - 3.5, L.BAWAH)
L.teks("LEGENDA (PANEL A DAN B)", xl, y, 100, 4, 8, True)
sem = panel[1][3] if len(panel[1][4]) >= len(panel[0][4]) else panel[0][3]
L.legenda(xl, y + 3, 66, [("Tema", [sem[0], sem[2], sem[1]]), ("Batas administrasi", [sem[4]])])
L.legenda(xl + 65, y + 3, 55, [("Perhubungan", [sem[5], sem[6]]), ("Perairan dan bangunan", [panel[0][3][7], sem[8], sem[9]])])

L.judul(JUDUL.replace(" dari", "\ndari"), "Kota Jakarta Barat dan Kota Semarang, 2026", "Peta 11.8", 32)
L.skala(peta[0], SKALA, 0.05, 4, ["Kedua panel memakai skala yang sama.", "Proyeksi: Transverse Mercator, UTM Zona 48 Selatan (A)", "   dan UTM Zona 49 Selatan (B)",
        "Datum: WGS 84 (EPSG:32748 dan EPSG:32749)", "Grid: UTM 100 m (garis) dan geografis 15″ (tik biru)", "Arah utara: utara grid UTM"], 48)
x, y, w = L.blok(84, "DIAGRAM LOKASI")
c4, G = QgsCoordinateReferenceSystem.fromEpsgId(4326), QgsRectangle
m = L.inset(x, y, w, 34, [nas, ne], G(94.5, -11.5, 141.5, 6.5), c4, peta[0], "titik", "Diagram Indonesia")
o = QgsLayoutItemMapOverview("Panel B", m); m.overviews().addOverview(o); o.setLinkedMap(peta[1]); o.setFrameSymbol(m.overviews().overview(0).frameSymbol().clone())
m = L.inset(x, y + 35.5, w, 38, [reg, ne], G(106.3, -7.6, 111.2, -5.8), c4, peta[0], "titik", "Diagram Jawa")
o = QgsLayoutItemMapOverview("Panel B", m); m.overviews().addOverview(o); o.setLinkedMap(peta[1]); o.setFrameSymbol(m.overviews().overview(0).frameSymbol().clone())
L.uraian("SUMBER DATA", 56, [
    "1. Rute: Valhalla (layanan demo FOSSGIS), moda pejalan kaki, 22 Desember 2026 pukul 18.00 WIB.",
    "2. Penanda, jalan, rel, perairan, dan bangunan: © kontributor OpenStreetMap (ODbL 1.0), 22 Desember 2026. Kelas jalan disetarakan dari OSM.",
    f"3. {BATAS_BIG}. {AKSES}", "4. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 7.5)
L.uraian("CATATAN", L.BAWAH - L.y, [
    "• Rute dan waktu adalah hasil model, bukan pengamatan lapangan; bukan jaminan keamanan, mutu trotoar, atau akses kursi roda.",
    "• Penanda bukan pintu masuk yang terverifikasi.", "• Jaringan jalan pada peta adalah latar, bukan graf perhitungan rute.", TATA], 7.5, True)
L.simpan(os.path.join(PROYEK, "Rute-SNI.qgz"), os.path.join(KELUAR, "Layout"))
print("skala:", [m.scale() for m in peta], [q[4] for q in panel]); sys.stdout.flush(); os._exit(0)
