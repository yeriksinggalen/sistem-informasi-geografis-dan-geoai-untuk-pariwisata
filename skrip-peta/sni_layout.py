"""Modul bersama tata letak peta A3 lanskap untuk seluruh studi kasus buku.

Tata letak mengacu pada SNI 19-6727-2002, disesuaikan untuk peta tematik. Modul ini
hanya mengatur penyajian; tidak menghitung atau mengubah data analisis.
Dijalankan dengan Python bawaan QGIS 4.x (tanpa membuka jendela QGIS).
"""
import base64
import os

os.environ["OGR_SQLITE_JOURNAL"] = "DELETE"  # tanpa mode WAL: berkas GPKG sumber tidak disentuh

from qgis.core import *
from qgis.PyQt.QtCore import QRectF, Qt
from qgis.PyQt.QtGui import QColor, QFont

SINI = os.path.dirname(os.path.abspath(__file__))
SANS, SERIF = "Arial", "Times New Roman"
HITAM, TEKS, REDUP = "#000000", "#1a1a1a", "#444444"
AIR, AIR_GARIS, AIR_TEKS = "#cfe6f3", "#2f86bd", "#1c5f93"
PENYUSUN = "Dr. Yerik Afrianto Singgalen, M.Si., M.Kom."
MM = Qgis.RenderUnit.Millimeters
LMM = Qgis.LayoutUnit.Millimeters

TATA = "• Tata letak mengacu pada SNI 19-6727-2002 (disesuaikan untuk peta tematik)."
BIG25 = "Rupabumi Indonesia 1:25.000, Badan Informasi Geospasial (BIG)"
BATAS_BIG = "Batas dan nama wilayah: BIG, edisi Juni 2026 (sebagian indikatif)"
AKSES = "Data BIG diakses 22 Desember 2026."

# Satu palet ESA WorldCover untuk bab 5, 8, dan 12 (kelas asli ESA, bukan SNI 7645-1).
WORLDCOVER = {
    10: ("Tutupan pohon", "#4f9160"), 20: ("Semak", "#b3a04c"), 30: ("Padang rumput", "#bcd98a"),
    40: ("Lahan pertanian", "#f4e097"), 50: ("Terbangun", "#cf4d48"), 60: ("Gundul/jarang vegetasi", "#c4ad97"),
    70: ("Salju/es", "#f2f2f2"), 80: ("Perairan", AIR), 90: ("Lahan basah herba", "#6fbfb4"),
    95: ("Mangrove", "#1f5f5b"), 100: ("Lumut", "#e6dfb0"),
}

SVG_CANDI = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M12 1 L13.3 5 L15.5 8 L15.5 10.5 L18.5 10.5 L18.5 14 L21 14 L21 17.5 L23 17.5 L23 22 L1 22 L1 17.5 L3 17.5 L3 14 L5.5 14 L5.5 10.5 L8.5 10.5 L8.5 8 L10.7 5 Z" fill="#8c1c13" stroke="#ffffff" stroke-width="1.3" stroke-linejoin="round"/><path d="M10 22 L10 17.5 Q12 14.5 14 17.5 L14 22 Z" fill="#ffffff"/></svg>"""
SVG_UTARA = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 60"><path d="M20 2 L35 57 L20 45 Z" fill="#ffffff" stroke="#000000" stroke-width="1.6" stroke-linejoin="round"/><path d="M20 2 L5 57 L20 45 Z" fill="#000000" stroke="#000000" stroke-width="1.6" stroke-linejoin="round"/></svg>"""


def b64(svg):
    return "base64:" + base64.b64encode(svg.encode()).decode()


def angka(v, d=0):
    """Format angka Indonesia: titik ribuan, koma desimal."""
    return f"{v:,.{d}f}".replace(",", "\0").replace(".", ",").replace("\0", ".").replace("-", "−")


def mulai():
    app = QgsApplication([], False)
    app.initQgis()
    p = QgsProject.instance()
    p.clear()
    p.setFilePathStorage(Qgis.FilePathType.Relative)
    return app, p


def siapkan(bab, sub, epsg, judul):
    """Folder data, folder keluaran, dan proyek; argumen pertama skrip = folder draf."""
    import sys
    data = os.path.normpath(os.path.join(SINI, "..", bab, sub))
    keluar = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(SINI, "..", "..", "Layout", bab, sub))
    app, p = mulai()
    crs = QgsCoordinateReferenceSystem.fromEpsgId(epsg)
    p.setCrs(crs)
    p.setTitle(judul)
    return data, keluar, (sys.argv[1] if len(sys.argv) > 1 else data), app, p, crs


def vektor(gpkg, layer, nama, saring=""):
    v = QgsVectorLayer(f"{gpkg}|layername={layer}", nama, "ogr")
    if not v.isValid():
        return None
    if saring:
        assert v.setSubsetString(saring), saring
    return v


def raster(path, nama):
    r = QgsRasterLayer(path, nama, "gdal")
    assert r.isValid(), path
    return r


# ---------------------------------------------------------------- teks dan label
def fmt(ukuran, tebal=False, miring=False, warna=TEKS, keluarga=SANS, halo=0.0, spasi=1.0):
    f = QFont(keluarga)
    f.setBold(tebal)
    f.setItalic(miring)
    t = QgsTextFormat()
    t.setFont(f)
    t.setSize(ukuran)
    t.setSizeUnit(Qgis.RenderUnit.Points)
    t.setColor(QColor(warna))
    t.setLineHeight(spasi)
    if halo:
        b = QgsTextBufferSettings()
        b.setEnabled(True)
        b.setSize(halo)
        b.setSizeUnit(MM)
        b.setColor(QColor(255, 255, 255, 215))
        t.setBuffer(b)
    return t


def labeli(layer, ekspresi, format_, tempat=None, prioritas=5, jarak=None, z=0, ulang=None, semua=False, kuadran=None, bungkus=None):
    s = QgsPalLayerSettings()
    s.fieldName, s.isExpression = ekspresi, True
    s.setFormat(format_)
    if tempat is not None:
        s.placement = tempat
    s.priority, s.zIndex = prioritas, z
    if jarak is not None:
        s.dist, s.distUnits = jarak, MM
    if ulang:
        s.repeatDistance, s.repeatDistanceUnit = ulang, MM
    if kuadran is not None:
        ps = s.pointSettings()
        ps.setQuadrant(kuadran)
        s.setPointSettings(ps)
    if bungkus:
        s.wrapChar = bungkus
        s.multilineAlign = Qgis.LabelMultiLineAlignment.Center
    if layer.geometryType() == Qgis.GeometryType.Line:
        ls = s.lineSettings()
        ls.setPlacementFlags(Qgis.LabelLinePlacementFlag.AboveLine | Qgis.LabelLinePlacementFlag.MapOrientation)
        ls.setMergeLines(True)
        s.setLineSettings(ls)
    if semua:
        ps = s.placementSettings()
        ps.setOverlapHandling(Qgis.LabelOverlapHandling.AllowOverlapIfRequired)
        s.setPlacementSettings(ps)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(s))
    layer.setLabelsEnabled(True)


# ---------------------------------------------------------------- simbol gaya RBI
def garis(warna, lebar, putus=None, ujung="round"):
    d = {"line_color": warna, "line_width": str(lebar), "capstyle": ujung, "joinstyle": "round"}
    if putus:
        d.update({"use_custom_dash": "1", "customdash": putus, "customdash_unit": "MM", "capstyle": "flat"})
    return QgsLineSymbol.createSimple(d)


def bidang(isi, tepi=None, lebar=0.1):
    return QgsFillSymbol.createSimple({"color": isi, "outline_color": tepi or isi, "outline_width": str(lebar),
                                       "outline_style": "solid" if tepi else "no"})


def tepi(warna, lebar, putus=None):
    """Bidang tanpa isi dengan garis tepi (dapat putus-putus)."""
    s = bidang("#ffffff")
    s.changeSymbolLayer(0, garis(warna, lebar, putus).takeSymbolLayer(0))
    return s


def jalan_simbol(isi, lebar, tepi, lebar_tepi, tingkat):
    s = garis(tepi, lebar + 2 * lebar_tepi)
    s.appendSymbolLayer(garis(isi, lebar).takeSymbolLayer(0))
    s.symbolLayer(0).setRenderingPass(tingkat)
    s.symbolLayer(1).setRenderingPass(tingkat + 10)
    return s


KELAS_JALAN = [  # (nilai REMARK pada RBI, label legenda); "Jalan Layang" = garis tepi jembatan, tidak digambar
    (["Jalan Setapak"], "Jalan setapak"), (["Jalan Lain"], "Jalan lain"), (["Jalan Lokal"], "Jalan lokal"),
    (["Jalan Kolektor"], "Jalan kolektor"), (["Jalan Arteri"], "Jalan arteri"),
]


def layer_jalan(gpkg, cakupan, crs, faktor=1.0, tanpa=()):
    v = vektor(gpkg, "jalan", "Jalan")
    ada = nilai_tampil(v, "REMARK", cakupan, crs)
    w = lambda x: x * faktor
    sim = {
        "Jalan setapak": lambda: garis("#6b5b4d", w(0.14), "1.1;0.7"),
        "Jalan lain": lambda: garis("#7a6a5c", w(0.18)),
        "Jalan lokal": lambda: jalan_simbol("#ffffff", w(0.42), "#4d4d4d", w(0.12), 1),
        "Jalan kolektor": lambda: jalan_simbol("#f58a3c", w(0.7), "#6e2c10", w(0.13), 2),
        "Jalan arteri": lambda: jalan_simbol("#e0342b", w(0.9), "#5e0f0b", w(0.15), 3),
    }
    kat, akar = [], QgsRuleBasedRenderer.Rule(None)
    for nilai, nama in KELAS_JALAN:
        if nama in tanpa or not ada.intersection(nilai):
            continue
        daftar = ",".join(f"'{n}'" for n in nilai)
        akar.appendChild(QgsRuleBasedRenderer.Rule(sim[nama](), 0, 0, f'"REMARK" IN ({daftar})', nama))
        kat.append(nama)
    r = QgsRuleBasedRenderer(akar)
    r.setUsingSymbolLevels(True)
    v.setRenderer(r)
    return v, kat


KELAS_BATAS = {1: ("Batas provinsi", 0.6, "5;1.2;0.6;1.2;0.6;1.2"), 2: ("Batas kabupaten/kota", 0.5, "4;1.2;0.6;1.2"),
               3: ("Batas kecamatan", 0.4, "2.4;1;0.5;1"), 4: ("Batas desa/kelurahan", 0.28, "0.5;0.9")}


def layer_batas(gpkg, cakupan, crs, tingkat=(1, 2, 3, 4), halo=False):
    v = vektor(gpkg, "batas", "Batas administrasi")
    ada = nilai_tampil(v, "KLBADM", cakupan, crs)
    akar = QgsRuleBasedRenderer.Rule(None)
    for k in tingkat:
        if k in ada:
            nama, lebar, putus = KELAS_BATAS[k]
            s = garis("#3a3a3a", lebar, putus)
            if halo:  # alas putih agar terbaca di atas citra
                s.insertSymbolLayer(0, garis("255,255,255,190", lebar + 0.35, ujung="flat").takeSymbolLayer(0))
            akar.appendChild(QgsRuleBasedRenderer.Rule(s, 0, 0, f'"KLBADM"={k}', nama))
    v.setRenderer(QgsRuleBasedRenderer(akar))
    return v


def layer_pantai(gpkg, lebar, cincin):
    """Garis pantai RBI; `cincin` = gid garis tertutup di laut yang tidak terdeteksi sebagai daratan pada citra."""
    v = vektor(gpkg, "garis_pantai", "Garis pantai")
    akar, syarat = QgsRuleBasedRenderer.Rule(None), f"\"gid\" IN ({','.join(map(str, cincin))})"
    akar.appendChild(QgsRuleBasedRenderer.Rule(garis("#1c5f93", lebar), 0, 0, f"NOT ({syarat})", "Garis pantai"))
    akar.appendChild(QgsRuleBasedRenderer.Rule(garis("#1c5f93", lebar, "0.9;0.6"), 0, 0, syarat, "Garis di laut (RBI)*"))
    v.setRenderer(QgsRuleBasedRenderer(akar))
    return v


def rel_simbol(faktor=1.0):
    """Jalan kereta api: garis hitam dengan balok melintang."""
    s = garis("#111111", 0.35 * faktor, ujung="flat")
    h = QgsHashedLineSymbolLayer(True, 2.0 * faktor)
    h.setHashLength(1.5 * faktor)
    h.setSubSymbol(garis("#111111", 0.28 * faktor, ujung="flat"))
    s.appendSymbolLayer(h)
    return s


def kelas_nilai(layer, kelas):
    """Tampilan raster nilai kontinu dalam kelas; kelas: [(batas atas, warna, label)], batas terakhir None."""
    f = QgsColorRampShader()
    f.setColorRampType(Qgis.ShaderInterpolationMethod.Discrete)
    f.setColorRampItemList([QgsColorRampShader.ColorRampItem(float("inf") if a is None else a, QColor(w), n) for a, w, n in kelas])
    sh = QgsRasterShader()
    sh.setRasterShaderFunction(f)
    layer.setRenderer(QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, sh))
    return layer


def nama_layer(gpkg, layer, nama, ekspresi, format_, saring="", tempat=None, prioritas=5, **k):
    """Layer yang hanya menampilkan nama (tanpa simbol)."""
    v = vektor(gpkg, layer, nama, saring)
    v.setRenderer(QgsNullSymbolRenderer())
    labeli(v, ekspresi, format_, tempat if tempat is not None else Qgis.LabelPlacement.Horizontal, prioritas, **k)
    return v


def posisi_label(layer, x, y, epsg):
    """Tetapkan letak label di titik (x, y) dalam CRS peta."""
    s = layer.labeling().settings()
    t = f"transform(make_point({x},{y}),'EPSG:{epsg}','{layer.crs().authid()}')"
    PP = QgsPalLayerSettings.Property
    for k, e in ((PP.PositionX, f"x({t})"), (PP.PositionY, f"y({t})"), (PP.Hali, "'Center'"), (PP.Vali, "'Half'")):
        s.dataDefinedProperties().setProperty(k, QgsProperty.fromExpression(e))
    layer.setLabeling(QgsVectorLayerSimpleLabeling(s))


def titik_nama(gpkg, nama, daftar, simbol, format_, layer="toponim", semua=True):
    """Titik toponim terpilih; daftar: [(NAMOBJ, bujur, lintang perkiraan, sisi label[, teks pengganti])]; simbol None = hanya nama."""
    v, ids = vektor(gpkg, layer, "cari"), {}
    for n, x, y, *_ in daftar:
        g = QgsGeometry.fromPointXY(QgsPointXY(x, y))
        d, ids[n] = min((f.geometry().distance(g), f.id()) for f in v.getFeatures() if f["NAMOBJ"] == n)
        assert d < 0.002, n
    v = vektor(gpkg, layer, nama, f"gid IN ({','.join(map(str, ids.values()))})")
    assert v.featureCount() == len(daftar)
    v.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple(simbol)) if simbol else QgsNullSymbolRenderer())
    kasus = lambda nilai: "CASE " + " ".join(f"WHEN \"NAMOBJ\"='{b[0]}' THEN {nilai(b)}" for b in daftar) + " END"
    labeli(v, kasus(lambda b: f"'{b[4] if len(b) > 4 else b[0]}'"), format_, Qgis.LabelPlacement.OverPoint, 9, z=8, semua=semua)
    s = v.labeling().settings()
    s.offsetUnits = MM
    SISI = {"atas": (1, "'0,-1.4'"), "kiri": (3, "'-1.6,0'"), "tengah": (4, "'0,0'"), "kanan": (5, "'1.6,0'"), "bawah": (7, "'0,1.4'"),
            "bawah kanan": (8, "'0.6,1'"), "bawah kiri": (6, "'-0.6,1'")}
    for k, i in ((QgsPalLayerSettings.Property.OffsetQuad, 0), (QgsPalLayerSettings.Property.OffsetXY, 1)):
        s.dataDefinedProperties().setProperty(k, QgsProperty.fromExpression(kasus(lambda b: SISI[b[3]][i])))
    v.setLabeling(QgsVectorLayerSimpleLabeling(s))
    return v


def nilai_tampil(layer, kolom, cakupan, crs):
    """Nilai atribut yang benar-benar terlihat di muka peta (dasar isi legenda)."""
    g = QgsGeometry.fromRect(cakupan)
    g.convertToMultiType()
    g = g.densifyByCount(20)
    g.transform(QgsCoordinateTransform(crs, layer.crs(), QgsProject.instance()))
    return {f[kolom] for f in layer.getFeatures(QgsFeatureRequest(g.boundingBox())) if f.geometry().intersects(g)}


def palet(layer, kelas):
    layer.setRenderer(QgsPalettedRasterRenderer(layer.dataProvider(), 1, [
        QgsPalettedRasterRenderer.Class(k, QColor(w), n) for k, (n, w) in kelas.items()]))
    return layer


def cakupan_pas(tengah, lebar_mm, tinggi_mm, skala):
    """Cakupan yang ukurannya tepat sama dengan ukuran item peta pada skala bulat."""
    w, h = lebar_mm * skala / 2000, tinggi_mm * skala / 2000
    return QgsRectangle(tengah.x() - w, tengah.y() - h, tengah.x() + w, tengah.y() + h)


# ---------------------------------------------------------------- lembar peta
class Lembar:
    LEBAR, TINGGI, KOLOM = 420, 297, 95
    KIRI, ATAS, KANAN, BAWAH = 9, 9, 411, 288

    def __init__(self, proyek, nama):
        self.p = proyek
        self.l = QgsPrintLayout(proyek)
        self.l.initializeDefaults()
        self.l.setName(nama)
        self.l.renderContext().setDpi(300)
        self.l.pageCollection().pages()[0].setPageSize(QgsLayoutSize(self.LEBAR, self.TINGGI))
        self.kotak(7, 7, 406, 283, tepi=HITAM, tebal=0.7)
        self.kotak(self.KIRI, self.ATAS, 402, 279, tepi=HITAM, tebal=0.2)
        self.xk = self.KANAN - self.KOLOM
        self.y = self.ATAS
        self.garis(self.xk, self.ATAS, self.xk, self.BAWAH)

    def _pasang(self, it, x, y, w=None, h=None):
        self.l.addLayoutItem(it)
        it.attemptMove(QgsLayoutPoint(x, y, LMM))
        if w is not None:
            it.attemptResize(QgsLayoutSize(w, h, LMM))
        return it

    def kotak(self, x, y, w, h, isi=None, tepi=None, tebal=0.2, simbol=None):
        s = QgsLayoutItemShape(self.l)
        s.setShapeType(QgsLayoutItemShape.Shape.Rectangle)
        s.setSymbol(simbol or QgsFillSymbol.createSimple({
            "color": isi or "#ffffff", "style": "solid" if isi else "no", "outline_color": tepi or "#000000",
            "outline_width": str(tebal), "outline_style": "solid" if tepi else "no"}))
        return self._pasang(s, x, y, w, h)

    def garis(self, x1, y1, x2, y2, tebal=0.2, warna=HITAM):
        from qgis.PyQt.QtCore import QPointF
        from qgis.PyQt.QtGui import QPolygonF
        g = QgsLayoutItemPolyline(QPolygonF([QPointF(x1, y1), QPointF(x2, y2)]), self.l)
        g.setSymbol(garis(warna, tebal, ujung="flat"))
        self.l.addLayoutItem(g)
        return g

    def teks(self, t, x, y, w, h, ukuran=7.5, tebal=False, rata="kiri", tegak="atas", **k):
        a = QgsLayoutItemLabel(self.l)
        a.setText(t)
        a.setTextFormat(fmt(ukuran, tebal, **k))
        a.setMarginX(0)
        a.setMarginY(0)
        a.setHAlign({"kiri": Qt.AlignmentFlag.AlignLeft, "tengah": Qt.AlignmentFlag.AlignHCenter,
                     "kanan": Qt.AlignmentFlag.AlignRight}[rata])
        a.setVAlign({"atas": Qt.AlignmentFlag.AlignTop, "tengah": Qt.AlignmentFlag.AlignVCenter}[tegak])
        return self._pasang(a, x, y, w, h)

    def gambar(self, svg, x, y, w, h):
        g = QgsLayoutItemPicture(self.l)
        g.setPicturePath(b64(svg), Qgis.PictureFormat.SVG)
        return self._pasang(g, x, y, w, h)

    # ---- muka peta
    def peta(self, x, y, w, h, layer, cakupan, skala, crs, latar="#ffffff", id_="Muka peta"):
        m = QgsLayoutItemMap(self.l)
        self._pasang(m, x, y, w, h)
        m.setId(id_)
        m.setCrs(crs)
        m.setLayers(layer)
        m.setKeepLayerSet(True)
        m.setKeepLayerStyles(True)
        m.setExtent(cakupan)
        m.setLabelMargin(QgsLayoutMeasurement(1.2, LMM))
        m.setBackgroundEnabled(True)
        m.setBackgroundColor(QColor(latar))
        m.setFrameEnabled(True)
        m.setFrameStrokeWidth(QgsLayoutMeasurement(0.35, LMM))
        if skala:
            nyata = cakupan.width() / (m.rect().width() / 1000)
            assert abs(nyata / skala - 1) < 5e-4, f"skala {nyata} != {skala}"
        return m

    def grid(self, m, utm, geo_menit, sisi=("kiri", "kanan", "atas", "bawah"), ukuran=7):
        """Garis UTM tipis berlabel dan tik geografis (derajat-menit) di sisi muka peta."""
        S = QgsLayoutItemMapGrid
        sisi_q = {"kiri": S.BorderSide.Left, "kanan": S.BorderSide.Right, "atas": S.BorderSide.Top, "bawah": S.BorderSide.Bottom}

        def siapkan(nama, interval, jarak, warna, ekspresi):
            g = QgsLayoutItemMapGrid(nama, m)
            m.grids().addGrid(g)
            g.setIntervalX(interval)
            g.setIntervalY(interval)
            g.setAnnotationEnabled(True)
            g.setAnnotationFormat(S.AnnotationFormat.CustomFormat)
            g.setAnnotationExpression(ekspresi)
            g.setAnnotationTextFormat(fmt(ukuran, warna=warna))
            g.setAnnotationFrameDistance(jarak)
            for n, q in sisi_q.items():
                tampil = S.DisplayMode.LatitudeOnly if n in ("kiri", "kanan") else S.DisplayMode.LongitudeOnly
                g.setAnnotationDisplay(tampil if n in sisi else S.DisplayMode.HideAll, q)
                g.setAnnotationPosition(S.AnnotationPosition.OutsideMapFrame, q)
            g.setAnnotationDirection(S.AnnotationDirection.Vertical, S.BorderSide.Left)
            g.setAnnotationDirection(S.AnnotationDirection.VerticalDescending, S.BorderSide.Right)
            return g

        ribu = "replace(format_number(@grid_number,0,'en'),',','.')"
        e = m.extent()  # label utara yang terlalu dekat sudut dihilangkan agar tidak menabrak label timur
        d = 5 * e.height() / m.rect().height()
        g = siapkan("Grid UTM", utm, 0.8, TEKS, f"CASE WHEN @grid_axis='x' THEN {ribu} || ' mT' "
                    f"WHEN @grid_number BETWEEN {e.yMinimum() + d} AND {e.yMaximum() - d} THEN {ribu} || ' mU' ELSE '' END")
        g.setStyle(S.GridStyle.Solid)
        g.setLineSymbol(garis("#66333333", 0.1, ujung="flat"))
        det = "round(abs(@grid_number)*3600)"
        detik = f" || lpad(to_string({det}%60),2,'0') || '″'" if geo_menit < 1 else ""
        g = siapkan("Grid geografis", geo_menit / 60, 3.2, "#1c5f93",
                    f"to_string(floor({det}/3600)) || '°' || lpad(to_string(floor(({det}%3600)/60)),2,'0') || '′'{detik} || ' ' || "
                    "if(@grid_axis='x','BT',if(@grid_number<0,'LS','LU'))")
        g.setCrs(QgsCoordinateReferenceSystem.fromEpsgId(4326))
        g.setStyle(S.GridStyle.FrameAnnotationsOnly)
        g.setFrameStyle(S.FrameStyle.ExteriorTicks)
        g.setFrameWidth(0.7)
        g.setFramePenSize(0.15)
        g.setFramePenColor(QColor("#1c5f93"))
        m.updateBoundingRect()

    # ---- kolom informasi tepi
    def blok(self, tinggi, judul=None):
        """Buat kotak kolom kanan setinggi `tinggi` mm; kembalikan (x, y, lebar) isi."""
        y0 = self.y
        self.y += tinggi
        assert self.y <= self.BAWAH + 0.01, f"kolom melebihi lembar: {self.y}"
        if self.y < self.BAWAH - 0.01:
            self.garis(self.xk, self.y, self.KANAN, self.y)
        x, w = self.xk + 3, self.KOLOM - 6
        if judul:
            self.teks(judul, x, y0 + 1.8, w, 4, 8, True)
            return x, y0 + 6.6, w
        return x, y0 + 2, w

    def judul(self, judul, sub, nomor, tinggi=34, ukuran=13):
        x, y, w = self.blok(tinggi)
        self.teks(judul.upper(), x, y + 0.5, w, tinggi - 17, ukuran, True, "tengah", "tengah")
        self.teks(sub, x, y + tinggi - 15.5, w, 7, 8.5, False, "tengah", "tengah")
        self.teks(nomor, x, y + tinggi - 7.5, w, 4, 8, True, "tengah", "tengah", warna=REDUP)

    def skala(self, m, skala, segmen, jumlah, baris_proyeksi, tinggi=45):
        x, y, w = self.blok(tinggi)
        self.gambar(SVG_UTARA, x + 3, y + 5.2, 10, 15)
        self.teks("U", x + 3, y + 0.4, 10, 5, 10, True, "tengah")
        self.teks(f"SKALA 1:{angka(skala)}", x + 18, y + 1, w - 18, 5.5, 11, True, "tengah")
        s = QgsLayoutItemScaleBar(self.l)
        s.setLinkedMap(m)
        s.setStyle("Single Box")
        s.setUnits(Qgis.DistanceUnit.Meters if segmen < 1 else Qgis.DistanceUnit.Kilometers)
        s.setUnitsPerSegment(segmen * 1000 if segmen < 1 else segmen)
        s.setMapUnitsPerScaleBarUnit(1)
        s.setNumberOfSegments(jumlah)
        s.setNumberOfSegmentsLeft(0)
        s.setUnitLabel(" m" if segmen < 1 else " km")
        n = QgsBasicNumericFormat()
        n.setNumberDecimalPlaces(2)
        n.setShowTrailingZeros(False)
        n.setDecimalSeparator(",")
        n.setThousandsSeparator(".")
        s.setNumericFormat(n)
        s.setTextFormat(fmt(7))
        s.setHeight(1.8)
        s.setLabelBarSpace(1)
        s.setBoxContentSpace(0.5)
        self.l.addLayoutItem(s)
        s.update()
        lebar = segmen * 1e6 / skala * jumlah
        s.attemptMove(QgsLayoutPoint(x + 18 + (w - 18 - lebar) / 2 - 2, y + 9, LMM))
        self.teks("\n".join(baris_proyeksi), x, y + 22.5, w, tinggi - 25, 7.2, spasi=1.05)

    def legenda(self, x, y, w, isi, simbol=(8, 3.4), ukuran=7.5, jarak=0.9):
        """isi: daftar (judul grup, [layer, ...]); hanya nama awam, tanpa nama teknis."""
        g = QgsLayoutItemLegend(self.l)
        g.setAutoUpdateModel(False)
        akar = g.model().rootGroup()
        akar.clear()
        for grup, daftar in isi:
            n = akar.addGroup(grup) if grup else akar
            for lay in daftar:
                hanya = None
                if isinstance(lay, tuple):  # (layer, [indeks simpul yang ditampilkan])
                    lay, hanya = lay
                nl = n.addLayer(lay)
                if hanya is not None:
                    QgsMapLayerLegendUtils.setLegendNodeOrder(nl, hanya)
                    g.model().refreshLayerLegend(nl)
                if not (isinstance(lay, QgsVectorLayer) and isinstance(lay.renderer(), QgsSingleSymbolRenderer)):
                    QgsLegendRenderer.setNodeLegendStyle(nl, QgsLegendStyle.Style.Hidden)
                if isinstance(lay, QgsRasterLayer):  # buang simpul "Band 1"
                    j = len(g.model().layerLegendNodes(nl))
                    QgsMapLayerLegendUtils.setLegendNodeOrder(nl, list(range(1, j)))
                    g.model().refreshLayerLegend(nl)
        K = QgsLegendStyle.Style
        for k, f in ((K.Group, fmt(ukuran, True)), (K.Subgroup, fmt(ukuran)), (K.SymbolLabel, fmt(ukuran))):
            st = g.style(k)
            st.setTextFormat(f)
            g.setStyle(k, st)
        g.rstyle(K.Group).setMargin(QgsLegendStyle.Side.Top, 2)
        g.rstyle(K.Group).setMargin(QgsLegendStyle.Side.Bottom, 0.3)
        g.rstyle(K.Subgroup).setMargin(QgsLegendStyle.Side.Top, jarak)
        g.rstyle(K.Symbol).setMargin(QgsLegendStyle.Side.Top, jarak)
        g.rstyle(K.SymbolLabel).setMargin(QgsLegendStyle.Side.Left, 1.8)
        g.setSymbolWidth(simbol[0])
        g.setSymbolHeight(simbol[1])
        g.setBoxSpace(0)
        g.setBackgroundEnabled(False)
        g.setResizeToContents(True)
        self._pasang(g, x, y)
        g.adjustBoxSize()
        self.l.refresh()
        return y + g.rect().height()

    def inset(self, x, y, w, h, layer, cakupan, crs, acuan, gaya, id_, latar=AIR):
        """Diagram lokasi; `acuan` = muka peta utama, digambar sebagai kotak/titik cakupan."""
        c = QgsRectangle(cakupan)  # samakan rasio dengan bingkai, tanpa pita kosong
        if c.width() / c.height() > w / h:
            t = (c.width() * h / w - c.height()) / 2
            c = QgsRectangle(c.xMinimum(), c.yMinimum() - t, c.xMaximum(), c.yMaximum() + t)
        else:
            t = (c.height() * w / h - c.width()) / 2
            c = QgsRectangle(c.xMinimum() - t, c.yMinimum(), c.xMaximum() + t, c.yMaximum())
        m = self.peta(x, y, w, h, layer, c, None, crs, latar, id_)
        m.setFrameStrokeWidth(QgsLayoutMeasurement(0.2, LMM))
        o = QgsLayoutItemMapOverview("Cakupan peta", m)
        m.overviews().addOverview(o)
        o.setLinkedMap(acuan)
        if gaya == "titik":
            t = QgsMarkerSymbol.createSimple({"name": "circle", "color": "#e0342b", "outline_color": "#ffffff",
                                              "outline_width": "0.3", "size": "2.6"})
            s = QgsFillSymbol()
            s.deleteSymbolLayer(0)
            c_ = QgsCentroidFillSymbolLayer()
            c_.setSubSymbol(t)
            s.appendSymbolLayer(c_)
        else:
            s = QgsFillSymbol.createSimple({"color": "224,52,43,60", "outline_color": "#e0342b", "outline_width": "0.5"})
        o.setFrameSymbol(s)
        return m

    def tabel(self, x, y, kolom, baris, tinggi=4.6, ukuran=7.5, contoh=None, total=False):
        """kolom: [(judul, lebar, rata)]; contoh: warna kotak per baris (kolom pertama)."""
        w = sum(k[1] for k in kolom)
        self.kotak(x, y, w, tinggi, isi="#e9eef0")
        self.garis(x, y, x + w, y, 0.25)
        data = [[k[0] for k in kolom]] + baris
        for i, b in enumerate(data):
            yy, xx = y + i * tinggi, x
            akhir = total and i == len(data) - 1
            for j, (k, sel) in enumerate(zip(kolom, b)):
                geser = 0
                if contoh and j == 0:
                    geser = 9
                    if i and i - 1 < len(contoh) and contoh[i - 1]:
                        self.kotak(xx + 1, yy + 0.8, 6.5, tinggi - 1.6, contoh[i - 1], "#555555", 0.1)
                self.teks(sel, xx + 1 + geser, yy, k[1] - 2 - geser, tinggi, ukuran, i == 0 or akhir, k[2], "tengah")
                xx += k[1]
            self.garis(x, yy + tinggi, x + w, yy + tinggi, 0.25 if i == 0 or i == len(data) - 1 else 0.08,
                       HITAM if i == 0 or i == len(data) - 1 else "#999999")
            if akhir:
                self.garis(x, yy, x + w, yy, 0.2)
        return y + len(data) * tinggi

    def daftar(self, x, y, lebar, isi, tinggi=4.8, kolom=1, ukuran=7.5):
        """Legenda kotak warna: isi [(warna, teks)]; kembalikan y akhir."""
        baris = -(-len(isi) // kolom)
        for i, (wn, tx) in enumerate(isi):
            xx, yy = x + (i // baris) * lebar / kolom, y + (i % baris) * tinggi
            self.kotak(xx, yy + (tinggi - 3) / 2, 6.5, 3, wn, "#555555", 0.1)
            self.teks(tx, xx + 8.5, yy, lebar / kolom - 9, tinggi, ukuran, tegak="tengah")
        return y + baris * tinggi

    def diagram(self, tinggi, nas, reg, ne, wilayah, acuan, bagi=0.47):
        """Blok diagram lokasi: Indonesia lalu provinsi/kabupaten (wilayah = xmin, ymin, xmax, ymax derajat)."""
        x, y, w = self.blok(tinggi, "DIAGRAM LOKASI")
        c4 = QgsCoordinateReferenceSystem.fromEpsgId(4326)
        h = tinggi - 6.6 - 3 - 1.5
        self.inset(x, y, w, h * bagi, [nas, ne], QgsRectangle(94.5, -11.5, 141.5, 6.5), c4, acuan, "titik", "Diagram Indonesia")
        self.inset(x, y + h * bagi + 1.5, w, h * (1 - bagi), [reg, ne], QgsRectangle(*wilayah), c4, acuan, "kotak", "Diagram wilayah")

    def uraian(self, judul, tinggi, baris, ukuran=7.5, penyusun=False):
        x, y, w = self.blok(tinggi, judul)
        self.teks("\n".join(baris), x, y - 0.6, w, tinggi - (13 if penyusun else 7), ukuran)
        if penyusun:
            self.teks(f"Penyusun: {PENYUSUN} · 2026", x, self.y - 6.5, w, 4, 7, True)

    # ---- simpan
    def simpan(self, qgz, keluaran, templat=None):
        self.p.layoutManager().addLayout(self.l)
        assert self.p.write(qgz), "proyek gagal disimpan"
        self.l.saveAsTemplate(templat or os.path.splitext(qgz)[0] + ".qpt", QgsReadWriteContext())
        e = QgsLayoutExporter(self.l)
        g = QgsLayoutExporter.ImageExportSettings()
        g.dpi = 300
        assert e.exportToImage(keluaran + ".png", g) == QgsLayoutExporter.ExportResult.Success
        d = QgsLayoutExporter.PdfExportSettings()
        d.dpi = 300
        assert e.exportToPdf(keluaran + ".pdf", d) == QgsLayoutExporter.ExportResult.Success


# ---------------------------------------------------------------- diagram lokasi
def layer_inset(provinsi, kabupaten):
    """Lapisan diagram lokasi: Indonesia (provinsi disorot) dan provinsi (kabupaten disorot)."""
    g = os.path.join(SINI, "Inset-BIG.gpkg")
    daftar = ",".join(f"'{k}'" for k in ([kabupaten] if isinstance(kabupaten, str) else kabupaten))
    prov = ",".join(f"'{k}'" for k in ([provinsi] if isinstance(provinsi, str) else provinsi))
    nas = vektor(g, "kabkota", "Provinsi (diagram lokasi)")
    akar = QgsRuleBasedRenderer.Rule(None)
    akar.appendChild(QgsRuleBasedRenderer.Rule(bidang("#d9773f", "#d9773f", 0.05), 0, 0, f"\"WADMPR\" IN ({prov})", "Provinsi lokasi"))
    akar.appendChild(QgsRuleBasedRenderer.Rule(bidang("#c3cbb2", "#c3cbb2", 0.05), 0, 0, "ELSE", "Provinsi lain"))
    nas.setRenderer(QgsRuleBasedRenderer(akar))
    reg = vektor(g, "kabkota", "Kabupaten/kota (diagram lokasi)")
    akar = QgsRuleBasedRenderer.Rule(None)
    akar.appendChild(QgsRuleBasedRenderer.Rule(bidang("#e8a87c", "#6b6b6b", 0.15), 0, 0, f"\"WADMKK\" IN ({daftar})", "Lokasi kajian"))
    akar.appendChild(QgsRuleBasedRenderer.Rule(bidang("#f3efe2", "#6b6b6b", 0.15), 0, 0, "ELSE", "Kabupaten/kota lain"))
    reg.setRenderer(QgsRuleBasedRenderer(akar))
    labeli(reg, "\"WADMKK\"", fmt(7, halo=0.5), Qgis.LabelPlacement.Horizontal)
    ne = QgsVectorLayer(os.path.join(SINI, "..", "BAB 07", "Subbab 7.8", "natural-earth", "ne_110m_admin_0_countries.shp"), "Negara lain (diagram lokasi)", "ogr")
    assert ne.isValid() and ne.setSubsetString("\"ADM0_A3\" NOT IN ('IDN')")
    ne.setRenderer(QgsSingleSymbolRenderer(bidang("#e6e6e6", "#e6e6e6", 0.05)))
    return nas, reg, ne
