"""Data titik dan peta dasar bersama untuk Bab 3.8 dan 13.8 (Kabupaten Ciamis dan Pangandaran, 1:400.000)."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *

P, SKALA, W, H = Qgis.LabelPlacement, 400000, 188, 256
KAB = ("Ciamis", "Pangandaran")
RBI = os.path.join(SINI, "..", "BAB 03", "Subbab 3.8", "Ciamis-Pangandaran-RBI.gpkg")
SINGKATAN = {"BSA", "TWA", "KACA"}


def rapi(n):
    """Nama untuk penyajian: huruf kapital seluruhnya diubah menjadi huruf awal kapital; ejaan tetap."""
    n = " ".join(n.split())
    def kata(k):
        return k if k in ("BSA", "TWA", "(dr.", "Abu", "Hanifah)") or not k.strip("()").isupper() else (k[0] + k[1:].capitalize() if k[0] == "(" else k.capitalize())
    return " ".join(kata(k) for k in n.split(" "))


def baca(D):
    """Titik SISParnas; CSV = GeoJSON = batas wilayah = ringkasan. Nomor urut: kabupaten lalu nama."""
    T = list(csv.DictReader(open(os.path.join(D, "Daftar-Titik-DTW.csv"), encoding="utf-8-sig")))
    T.sort(key=lambda b: (b["kabupaten"], rapi(b["nama"]).upper()))
    v = QgsVectorLayer(os.path.join(D, "Titik-DTW.geojson"), "Titik daya tarik wisata", "ogr"); assert v.isValid()
    F = {f["sisparnas_id"]: f for f in v.getFeatures()}
    batas = QgsVectorLayer(os.path.join(D, "Batas-Wilayah.gpkg") + "|layername=batas_kabupaten", "Kabupaten kajian", "ogr")
    PL = [f for f in batas.getFeatures()]
    assert len(T) == len(F) == v.featureCount() == 92
    for b in T:
        f = F[b["sisparnas_id"]]; q = f.geometry().asPoint()
        assert f["nama"] == b["nama"] and f["kabupaten"] == b["kabupaten"] and f["kelas"] == (b["kelas"] if b["kelas"] not in KAB else f["kelas"])
        assert abs(q.x() - float(b["longitude"])) < 1e-7 and abs(q.y() - float(b["latitude"])) < 1e-7
        assert any(b["kabupaten"] in [str(a) for a in z.attributes()] and z.geometry().contains(f.geometry()) for z in PL), b["nama"]
    r = {b["Kategori"]: int(b["Jumlah titik"]) for b in csv.DictReader(open(os.path.join(D, "Ringkasan.csv"), encoding="utf-8-sig"))}
    for k, n in r.items():
        assert n == sum(b["kelas"] == k for b in T), k
    assert sum(r.values()) == 92
    return T, v, batas, r


def dasar(crs, nama_kec=True):
    tr = QgsCoordinateTransform(QgsCoordinateReferenceSystem.fromEpsgId(4326), crs, QgsProject.instance())
    c = tr.transform(QgsPointXY(108.484, -7.462)); cakupan = cakupan_pas(c, W, H, SKALA)
    darat = vektor(RBI, "area_kec", "Wilayah sekitar"); darat.setRenderer(QgsSingleSymbolRenderer(bidang("#efece2", "#efece2", 0.1)))
    kajian = vektor(RBI, "area_kec", "Kabupaten Ciamis dan Pangandaran", "\"WADMKK\" IN ('Ciamis','Pangandaran')")
    kajian.setRenderer(QgsSingleSymbolRenderer(bidang("#fdfaf0", "#fdfaf0", 0.1)))
    assert kajian.featureCount() == 37
    pantai = vektor(RBI, "garis_pantai", "Garis pantai"); pantai.setRenderer(QgsSingleSymbolRenderer(garis("#1c5f93", 0.25)))
    sungai = vektor(RBI, "sungai_garis", "Sungai"); sungai.setRenderer(QgsSingleSymbolRenderer(garis("#7db8dc", 0.18)))
    # gid 40: bidang 10 km² tanpa nama di perbukitan, bukan badan sungai
    besar = vektor(RBI, "sungai_area", "Sungai besar", "gid<>40"); besar.setRenderer(QgsSingleSymbolRenderer(bidang("#5aa5d3", AIR_GARIS, 0.15)))
    labeli(besar, "if(trim(\"NAMOBJ\")<>'', \"NAMOBJ\", NULL)", fmt(7.5, False, True, AIR_TEKS, SERIF, 0.5), P.Horizontal, 5, ulang=120)
    jalan = vektor(RBI, "jalan", "Jalan"); akar = QgsRuleBasedRenderer.Rule(None)
    for n, isi, lebar, t, tt, k in (("Jalan arteri", "#f6cf65", 0.7, "#7a5a12", 0.13, 3), ("Jalan kolektor", "#ffffff", 0.4, "#777777", 0.11, 2)):
        akar.appendChild(QgsRuleBasedRenderer.Rule(jalan_simbol(isi, lebar, t, tt, k), 0, 0, f"\"REMARK\"='{n.title()}'", n))
    r = QgsRuleBasedRenderer(akar); r.setUsingSymbolLevels(True); jalan.setRenderer(r)
    rel = vektor(RBI, "kereta", "Jalan kereta api"); rel.setRenderer(QgsSingleSymbolRenderer(rel_simbol(0.6)))
    batas = layer_batas(RBI, cakupan, crs, tingkat=(1, 2, 3))
    for a in batas.renderer().rootRule().children():
        if a.label() == "Batas kecamatan": a.setSymbol(garis("#8a8a8a", 0.2, "1.6;0.7;0.3;0.7"))
    kec = nama_layer(RBI, "area_kec", "Nama kecamatan", "\"NAMOBJ\"", fmt(7, False, True, "#6a5f4a", halo=0.5), "\"WADMKK\" IN ('Ciamis','Pangandaran')", prioritas=3)
    gi = os.path.join(SINI, "Inset-BIG.gpkg")
    kab = nama_layer(gi, "kabkota", "Nama kabupaten/kota sekitar", "upper(if(\"WADMKK\" LIKE 'Kota%' OR \"WADMKK\" LIKE 'Kab%', \"WADMKK\", 'Kab. ' || \"WADMKK\"))",
                     fmt(8, True, warna="#8a8a8a", halo=0.7), "\"WADMKK\" IN ('Tasikmalaya','Kota Tasikmalaya','Majalengka','Kuningan','Cilacap','Kota Banjar','Brebes')", prioritas=6)
    utama = nama_layer(RBI, "area_kec", "Nama kabupaten kajian", "CASE WHEN \"NAMOBJ\"='Sadananya' THEN 'KAB. CIAMIS' WHEN \"NAMOBJ\"='Langkaplancar' THEN 'KAB. PANGANDARAN' END",
                       fmt(10, True, warna="#4a4a4a", halo=0.9), "\"NAMOBJ\" IN ('Sadananya','Langkaplancar') AND \"WADMKK\" IN ('Ciamis','Pangandaran')", prioritas=10, semua=True)
    s = utama.labeling().settings(); t_ = lambda k: f"{k}(CASE WHEN \"NAMOBJ\"='Sadananya' THEN make_point(108.425,-7.217) ELSE make_point(108.411,-7.5335) END)"
    for a, b in ((QgsPalLayerSettings.Property.PositionX, t_("x")), (QgsPalLayerSettings.Property.PositionY, t_("y")), (QgsPalLayerSettings.Property.Hali, "'Center'"), (QgsPalLayerSettings.Property.Vali, "'Half'")):
        s.dataDefinedProperties().setProperty(a, QgsProperty.fromExpression(b))
    utama.setLabeling(QgsVectorLayerSimpleLabeling(s))
    laut = titik_nama(RBI, "Nama teluk", [("Teluk Parigi", 108.5515, -7.7066, "bawah kanan")], None, fmt(8, False, True, AIR_TEKS, SERIF, 0.5))
    laut2 = titik_nama(RBI, "Nama teluk (2)", [("Teluk Pangandaran", 108.689, -7.6865, "tengah")], None, fmt(8, False, True, AIR_TEKS, SERIF, 0.5))
    posisi_label(laut2, 248700, 9147000, 32749)
    samudra = QgsVectorLayer("Point?crs=EPSG:4326&field=nama:string", "Nama samudra", "memory")
    f = QgsFeature(samudra.fields()); f["nama"] = "Samudra Hindia"; f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(108.63, -7.82)))
    samudra.dataProvider().addFeature(f); samudra.updateExtents(); samudra.setRenderer(QgsNullSymbolRenderer())
    labeli(samudra, "\"nama\"", fmt(13, False, True, AIR_TEKS, SERIF), P.OverPoint, 10, semua=True)
    atas = [laut, laut2, samudra, utama] + ([kec] if nama_kec else []) + [kab]
    return cakupan, atas, dict(batas=batas, jalan=jalan, rel=rel, pantai=pantai, sungai=sungai, besar=besar), [batas, jalan, rel, pantai, besar, sungai, kajian, darat]


def lembar(L, judul, sub, nomor, m, inset, sumber, catatan, t=(32, 42, 88, 62)):
    L.judul(judul, sub, nomor, t[0])
    L.skala(m, SKALA, 5, 4, ["Proyeksi: Transverse Mercator, UTM Zona 49 Selatan", "Datum: WGS 84 (EPSG:32749)",
            "Grid: UTM 10.000 m (garis) dan geografis 10′ (tik biru)", "Arah utara: utara grid UTM"], t[1])
    L.diagram(t[2], *inset, (107.6, -8.0, 109.35, -6.75), m)
    L.uraian("SUMBER DATA", t[3], sumber, 7.5)
    L.uraian("CATATAN", L.BAWAH - L.y, catatan, 7.5, True)
