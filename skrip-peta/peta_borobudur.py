"""Bab 1.8 - Peta komponen Situs Warisan Dunia Borobudur (A3, 1:20.000)."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *

D = os.path.normpath(os.path.join(SINI, "..", "BAB 01", "Subbab 1.8"))
KELUAR = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(SINI, "..", "..", "Layout", "BAB 01", "Subbab 1.8"))
PROYEK = sys.argv[1] if len(sys.argv) > 1 else D
RBI, DATA = os.path.join(D, "Borobudur-RBI.gpkg"), os.path.join(D, "Borobudur.gpkg")
SKALA = 20000
app, p = mulai()
crs = QgsCoordinateReferenceSystem.fromEpsgId(32749)
p.setCrs(crs); p.setTitle("Peta komponen Situs Warisan Dunia Borobudur")

# --- cakupan: di dalam raster relief, sehingga muka peta terisi penuh
W, H = 286, 256
relief = raster(os.path.join(D, "Borobudur-Hillshade.tif"), "Relief bayangan")
cakupan = cakupan_pas(relief.extent().center(), W, H, SKALA)
assert relief.extent().contains(cakupan)

# --- latar
r = QgsSingleBandGrayRenderer(relief.dataProvider(), 1)
ce = QgsContrastEnhancement(relief.dataProvider().dataType(1))
ce.setMinimumValue(120); ce.setMaximumValue(225)
ce.setContrastEnhancementAlgorithm(QgsContrastEnhancement.ContrastEnhancementAlgorithm.StretchToMinimumMaximum)
r.setContrastEnhancement(ce); relief.setRenderer(r)
relief.setOpacity(0.42)
relief.resampleFilter().setZoomedInResampler(QgsBilinearRasterResampler())  # hanya tampilan
permukiman = vektor(RBI, "permukiman", "Permukiman")
permukiman.setRenderer(QgsSingleSymbolRenderer(bidang("236,196,162,205", "#c79a78", 0.08)))
sungai_a = vektor(RBI, "sungai_area", "Sungai (badan air)")
sungai_a.setRenderer(QgsSingleSymbolRenderer(bidang("#b9dcf0", AIR_GARIS, 0.15)))
sungai = vektor(RBI, "sungai_garis", "Sungai", "\"REMARK\" <> 'Alur Sungai'")
akar = QgsRuleBasedRenderer.Rule(None)  # as sungai lebar tidak digambar; badan airnya sudah tampil
akar.appendChild(QgsRuleBasedRenderer.Rule(garis(AIR_GARIS, 0.4), 0, 0, "\"REMARK\"='Sungai Satu Garis'", "Sungai"))
tak_tampak = garis("0,0,0,0", 0.1)  # tetap ada agar nama sungai besar berlabel
akar.appendChild(QgsRuleBasedRenderer.Rule(tak_tampak, 0, 0, "ELSE", "As sungai lebar"))
sungai.setRenderer(QgsRuleBasedRenderer(akar))
alur = vektor(RBI, "sungai_garis", "Alur sungai", "\"REMARK\" = 'Alur Sungai'")
alur.setRenderer(QgsSingleSymbolRenderer(garis(AIR_GARIS, 0.18)))
jalan, kelas_jalan = layer_jalan(RBI, cakupan, crs, 1.25)
batas = layer_batas(RBI, cakupan, crs)

# --- tema
jarak = vektor(DATA, "jarak_geodesik", "Jarak geodesik antarcandi")
def dimensi(geser):
    s = garis("#8c1c13", 0.45, "2.4;1")
    s.symbolLayer(0).setOffset(geser); s.symbolLayer(0).setOffsetUnit(MM)
    return s
akar = QgsRuleBasedRenderer.Rule(None)
JAUH = "\"from_name\"='Candi Borobudur' AND \"to_name\"='Candi Mendut'"
akar.appendChild(QgsRuleBasedRenderer.Rule(dimensi(0), 0, 0, f"NOT ({JAUH})", "Jarak geodesik antarcandi"))
s = dimensi(9)
G = "transform($geometry,'EPSG:4326','EPSG:32749')"
for ujung in ("start", "end"):  # garis bantu dari candi ke garis ukur yang digeser
    f = QgsGeometryGeneratorSymbolLayer.create({"geometryModifier":
        f"with_variable('a', azimuth(start_point($geometry), end_point($geometry)), with_variable('q', {ujung}_point($geometry),"
        f" make_line(@q, project(@q, 9.8*20, @a + pi()/2))))".replace("$geometry", G).replace("make_line(", "transform(make_line(")[:-2]
        + ",'EPSG:32749','EPSG:4326')))", "SymbolType": "Line"})
    f.setSubSymbol(garis("#8c1c13", 0.4)); f.setUnits(Qgis.RenderUnit.MapUnits)
    s.appendSymbolLayer(f)
akar.appendChild(QgsRuleBasedRenderer.Rule(s, 0, 0, JAUH, "Borobudur-Mendut (garis digeser)"))
jarak.setRenderer(QgsRuleBasedRenderer(akar))
candi = vektor(DATA, "komponen_unesco", "Candi (Warisan Dunia)")
ms = QgsMarkerSymbol(); ms.changeSymbolLayer(0, QgsSvgMarkerSymbolLayer(b64(SVG_CANDI), 8.5))
candi.setRenderer(QgsSingleSymbolRenderer(ms))

# --- toponim
P = Qgis.LabelPlacement; Q = Qgis.LabelQuadrantPosition
labeli(candi, "\"nama\"", fmt(11, True, warna="#6d130c", halo=0.9), P.OverPoint, 10, z=9, semua=True, kuadran=Q.Above, jarak=None)
st = candi.labeling().settings(); st.yOffset, st.offsetUnits = -4.8, MM; candi.setLabeling(QgsVectorLayerSimpleLabeling(st))
desa = vektor(RBI, "area_desa", "Nama desa"); desa.setRenderer(QgsNullSymbolRenderer())
labeli(desa, "\"NAMOBJ\"", fmt(9.5, False, warna="#222222", halo=0.7), P.Horizontal, 7)
kec = vektor(RBI, "area_kec", "Nama kecamatan"); kec.setRenderer(QgsNullSymbolRenderer())
f = fmt(13, True, warna="#555555", halo=0.8); q = f.font(); q.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 3); f.setFont(q)
labeli(kec, "upper(\"NAMOBJ\")", f, P.Horizontal, 6)
dusun = vektor(RBI, "toponim", "Nama permukiman", "gid IN (SELECT min(gid) FROM toponim WHERE REMARK='Permukiman Lainnya' AND upper(NAMOBJ)<>'BOJONG SATU' GROUP BY upper(NAMOBJ))")
dusun.setRenderer(QgsNullSymbolRenderer())
labeli(dusun, "title(\"NAMOBJ\")", fmt(7, warna="#4a3a2e", halo=0.45), P.OverPoint, 2)
labeli(sungai, "CASE WHEN trim(\"NAMOBJ\")<>'' THEN \"NAMOBJ\" END", fmt(9, False, True, AIR_TEKS, SERIF, 0.6), P.Curved, 8, 0.6, ulang=110)
labeli(jarak, "replace(format_number(\"distance_km\",2,'en'),'.',',') || ' km'", fmt(9, True, warna="#8c1c13", halo=0.8), P.Line, 10, z=8, semua=True)
st = jarak.labeling().settings()
st.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.LabelDistance, QgsProperty.fromExpression(f"if({JAUH}, 9.9, 0.7)"))
st.distUnits = MM
st.dataDefinedProperties().setProperty(QgsPalLayerSettings.Property.LinePlacementOptions, QgsProperty.fromExpression(f"if({JAUH}, 'BL', 'AL')"))
jarak.setLabeling(QgsVectorLayerSimpleLabeling(st))

nas, reg, ne = layer_inset("Jawa Tengah", "Magelang")
urut = [candi, jarak, desa, kec, dusun, batas, jalan, sungai, alur, sungai_a, permukiman, relief]
p.addMapLayers(urut + [nas, reg, ne])

# --- lembar
L = Lembar(p, "Peta Komponen Situs Borobudur (A3)")
xm = L.KIRI + (L.xk - L.KIRI - W) / 2; ym = L.ATAS + (279 - H) / 2
m = L.peta(xm, ym, W, H, urut, cakupan, SKALA, crs, "#fbf8ee")
L.grid(m, 1000, 1)

L.judul("Peta Komponen Situs Warisan Dunia Borobudur", "Kabupaten Magelang, Provinsi Jawa Tengah, 2026", "Peta 1.8", 31)
L.skala(m, SKALA, 0.25, 4, ["Proyeksi: Transverse Mercator, UTM Zona 49 Selatan", "Datum: WGS 84 (EPSG:32749)",
        "Grid: UTM 1.000 m (garis) dan geografis 1′ (tik biru)", "Arah utara: utara grid UTM"], 41)

x, y, w = L.blok(54, "LEGENDA")
L.legenda(x, y - 2, 43, [("Tema", [candi, (jarak, [0])]), ("Batas administrasi", [batas]), ("Permukaan", [permukiman])])
L.legenda(x + 48, y - 2, 41, [("Perhubungan", [jalan]), ("Perairan", [(sungai, [0]), alur, sungai_a])])
g = QgsFillSymbol(); g.changeSymbolLayer(0, QgsGradientFillSymbolLayer(QColor("#8f8d88"), QColor("#fbf8ee")))
g.symbolLayer(0).setAngle(270)
L.kotak(x, y + 41.1, 8, 3.4, simbol=g); L.teks("Relief bayangan (DSM 30 m)", x + 9.8, y + 40.8, 38, 4, 7.5, tegak="tengah")

x, y, w = L.blok(73, "DIAGRAM LOKASI")
c4 = QgsCoordinateReferenceSystem.fromEpsgId(4326)
L.inset(x, y, w, 31, [nas, ne], QgsRectangle(94.5, -11.5, 141.5, 6.5), c4, m, "titik", "Diagram Indonesia")
L.inset(x, y + 32.5, w, 32, [reg], QgsRectangle(110.0, -7.78, 110.5, -7.3), c4, m, "kotak", "Diagram kabupaten")

x, y, w = L.blok(29, "JARAK GEODESIK (GARIS LURUS)")
km = {(b["dari"][6:], b["ke"][6:]): float(b["jarak_geodesik_km"]) for b in csv.DictReader(open(os.path.join(D, "Jarak-geodesik.csv")))}
for f in jarak.getFeatures():  # angka peta harus sama dengan CSV
    assert abs(km[(f["from_name"][6:], f["to_name"][6:])] - f["distance_km"]) < 1e-5
for i, ((a, b), v) in enumerate(km.items()):
    L.teks(f"Candi {a} – Candi {b}", x, y + i * 4.6, 62, 4.4, 8); L.teks(f"{angka(v, 2)} km", x + 62, y + i * 4.6, w - 62, 4.4, 8, True, "kanan")
L.teks("Garis Borobudur–Mendut digeser ke selatan agar terbaca; garis bantu menunjuk ke kedua candi.", x, y + 14.4, w, 7, 7)

x, y, w = L.blok(32.5, "SUMBER DATA")
L.teks("1. Titik candi: UNESCO World Heritage Centre, properti 592.\n"
       "2. Jalan, sungai, permukiman, toponim: Rupabumi Indonesia 1:25.000, Badan Informasi Geospasial (BIG).\n"
       "3. Batas wilayah: BIG, edisi Juni 2026 (batas desa sebagian indikatif). Data BIG diakses 22 Desember 2026.\n"
       "4. Relief: Copernicus GLO-30. Produced using Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH "
       "2014–2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.", x, y - 0.6, w, 31, 7)
x, y, w = L.blok(L.BAWAH - L.y)
L.teks("Catatan: jarak adalah garis lurus geodesik, bukan rute jalan. Bukan rujukan resmi batas wilayah. "
       "Tata letak mengacu pada SNI 19-6727-2002 (disesuaikan untuk peta tematik).", x, y - 0.5, w, 9.5, 7)
L.teks(f"Penyusun: {PENYUSUN} · 2026", x, y + 9.3, w, 4, 7, True)

d = os.path.join(PROYEK, "Borobudur-SNI.qgz")
L.simpan(d, os.path.join(KELUAR, "Borobudur-Layout"))
print("skala item:", m.scale(), "kelas jalan:", kelas_jalan); sys.stdout.flush(); os._exit(0)
