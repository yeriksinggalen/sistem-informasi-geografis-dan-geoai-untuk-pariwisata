"""Bab 4.8 - Pengamatan lingkungan Danau Toba dengan Sentinel-2 (A3, dua panel, 1:100.000)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *

JUDUL = "Pengamatan Lingkungan Danau Toba dengan Citra Sentinel-2"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 04", "Subbab 4.8", 32647, JUDUL)
RBI, SKALA = os.path.join(D, "Danau-Toba-RBI.gpkg"), 100000
P, Q = Qgis.LabelPlacement, Qgis.LabelQuadrantPosition
R = json.load(open(os.path.join(D, "NDVI-summary.json")))
DARAT, AIR6 = R["land_scl_4_5"], R["water_scl_6"]
assert DARAT["n"] + AIR6["n"] == R["valid_count"] and abs(R["valid_count"] / R["pixel_count"] * 100 - R["valid_pct"]) < 1e-9

# --- citra: hanya peregangan tampilan, nilai piksel tidak diubah
rgb = raster(os.path.join(D, "True-Color.tif"), "Citra Sentinel-2 warna alami")
r = QgsMultiBandColorRenderer(rgb.dataProvider(), 1, 2, 3)
REGANG = (18, 165)
for i, f in enumerate((r.setRedContrastEnhancement, r.setGreenContrastEnhancement, r.setBlueContrastEnhancement), 1):
    c = QgsContrastEnhancement(rgb.dataProvider().dataType(i)); c.setMinimumValue(REGANG[0]); c.setMaximumValue(REGANG[1])
    c.setContrastEnhancementAlgorithm(QgsContrastEnhancement.ContrastEnhancementAlgorithm.StretchToMinimumMaximum); f(c)
rgb.setRenderer(r); rgb.brightnessFilter().setGamma(1.25)
ndvi = raster(os.path.join(D, "NDVI.tif"), "NDVI")
assert ndvi.dataProvider().bandStatistics(1, Qgis.RasterBandStatistic.All).elementCount == R["valid_count"]
NDVI = [(0, "#a9835a", "≤ 0"), (0.2, "#e2cf9f", ">0–0,2"), (0.4, "#d5dd8c", ">0,2–0,4"), (0.6, "#98c564", ">0,4–0,6"),
        (0.8, "#4f9a47", ">0,6–0,8"), (None, "#1d6332", ">0,8")]
kelas_nilai(ndvi, NDVI)
air = palet(raster(os.path.join(D, "scl.tif"), "Air (masker SCL kelas 6)"), {6: ("Perairan", AIR)})

W, H = 144, 120
c = ndvi.extent().intersect(air.extent())
cakupan = cakupan_pas(c.center(), W, H, SKALA)
assert c.contains(cakupan)

# --- peta dasar RBI 1:50.000
jalan, kelas_jalan = layer_jalan(RBI, cakupan, crs, 0.7, tanpa=("Jalan setapak", "Jalan lain"))
batas = layer_batas(RBI, cakupan, crs, (2, 3), halo=True)
danau = vektor(RBI, "danau", "Tepi danau"); danau.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(
    {"style": "no", "outline_color": "#0f4c81", "outline_width": "0.3"})))
SATU = "gid IN (SELECT min(gid) FROM toponim WHERE {} GROUP BY upper(NAMOBJ))"
tempat = nama_layer(RBI, "toponim", "Nama permukiman", "\"NAMOBJ\"", fmt(8.5, True, warna="#1a1a1a", halo=0.7),
                    SATU.format("REMARK IN ('Ibukota Kelurahan','Ibukota Kecamatan','Ibukota Desa')"), P.OverPoint, 6)
gunung = vektor(RBI, "toponim", "Puncak (dolok)", SATU.format("REMARK='Gunung'"))
gunung.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({"name": "triangle", "color": "#5b3a1e", "outline_color": "#ffffff", "outline_width": "0.25", "size": "2.4"})))
labeli(gunung, "\"NAMOBJ\"", fmt(7.5, warna="#4a2d14", halo=0.6), P.AroundPoint, 7, 1.7)
air_nama = nama_layer(RBI, "toponim", "Nama perairan", "\"NAMOBJ\"", fmt(8.5, False, True, AIR_TEKS, SERIF, 0.6), SATU.format("REMARK='Teluk'"), P.OverPoint, 8)
danau_nama = nama_layer(RBI, "danau", "Nama danau", "\"NAMOBJ\"", fmt(15, False, True, AIR_TEKS, SERIF, 0.8, 1), "", P.Horizontal, 9)
posisi_label(danau_nama, 490200, 296100, 32647)
nas, reg, ne = layer_inset("Sumatera Utara", ("Simalungun", "Toba", "Samosir"))
dasar = [gunung, tempat, air_nama, danau_nama, batas, jalan, danau]
p.addMapLayers(dasar + [rgb, air, ndvi, nas, reg, ne])

TANPA = "#bdbdbd"
L = Lembar(p, "Pengamatan Lingkungan Danau Toba (A3)")
X, TP, peta = L.KIRI + 8.5, 139.5, []
for i, (j, lay) in enumerate([("A.  WARNA ALAMI (B4-B3-B2), 18 AGUSTUS 2025", [rgb]), ("B.  INDEKS VEGETASI NDVI, 18 AGUSTUS 2025", [air, ndvi])]):
    y0 = L.ATAS + i * TP
    L.teks(j, X, y0 + 1.3, W, 4.5, 9, True)
    m = L.peta(X, y0 + 12.5, W, H, dasar + lay, cakupan, SKALA, crs, TANPA, f"Panel {'AB'[i]}")
    L.grid(m, 2000, 2); peta.append(m)
XT = X + W + 8.5
L.garis(L.KIRI, L.ATAS + TP, L.xk, L.ATAS + TP); L.garis(XT, L.ATAS, XT, L.BAWAH)
x, w = XT + 4, L.xk - XT - 8

y = L.ATAS + 2
L.teks("KETERANGAN PANEL A: CITRA YANG DIPAKAI", x, y, w, 4, 8, True)
y = L.tabel(x, y + 5.5, [("Keterangan", 62, "kiri"), ("Nilai", w - 62, "kiri")], [
    ["Satelit dan produk", "Sentinel-2B, tingkat L2A"], ["Waktu perekaman", "18 Agustus 2025, 10.57 WIB"],
    ["Ukuran piksel", "10 m"], ["Jumlah piksel area kajian", angka(R["pixel_count"])],
    ["Piksel valid", f"{angka(R['valid_count'])} ({angka(R['valid_pct'], 2)}%)"], ["Tutupan awan seluruh ubin citra", f"{angka(R['tile_cloud_pct'], 2)}%"]], 8.6)
assert R["scene_datetime"].startswith("2025-08-18T03:57") and R["scene_id"].startswith("S2B")
L.garis(XT, y + 4, L.xk, y + 4); y += 6
L.teks("LEGENDA PETA DASAR (PANEL A DAN B)", x, y, w, 4, 8, True)
L.legenda(x, y + 3, 44, [("Perhubungan", [jalan])])
L.legenda(x + 47, y + 3, 44, [("Perairan", [danau]), ("Relief", [gunung])])
L.legenda(x + 94, y + 3, 44, [("Batas administrasi", [batas])])
y += 34
L.garis(XT, y, L.xk, y)
L.teks("CARA MEMBACA", x, y + 2.5, w, 4, 8, True)
L.teks("Panel A menampilkan rupa permukaan seperti dilihat mata. Panel B merangkum kerapatan hijau daun: makin tua warna hijau, makin tinggi NDVI. "
       "Kawasan terbangun di Parapat tampak terang pada panel A dan bernilai NDVI rendah pada panel B. Citra panel A dicerahkan hanya melalui peregangan tampilan; "
       "nilai piksel dan perhitungan NDVI tidak berubah.", x, y + 8, w, 24, 8)

y = L.ATAS + TP + 2
L.teks("KETERANGAN PANEL B: KELAS NDVI", x, y, w, 4, 8, True)
y = L.daftar(x + 1, y + 6, w, [(c_, n) for _, c_, n in NDVI] + [(AIR, "Perairan (NDVI tidak ditafsirkan)"), (TANPA, "Tanpa data (awan/bayangan)")], 9, 2) + 3
L.garis(XT, y, L.xk, y); y += 2.5
L.teks("RINGKASAN NDVI MENURUT MASKER SCL", x, y, w, 4, 8, True)
k = (w - 62) / 3
y = L.tabel(x, y + 5.5, [("Permukaan", 62, "kiri"), ("Jumlah piksel", k, "kanan"), ("Rata-rata", k, "kanan"), ("Median", k, "kanan")],
            [["Daratan (SCL kelas 4 dan 5)", angka(DARAT["n"]), angka(DARAT["mean"], 3), angka(DARAT["median"], 3)],
             ["Perairan (SCL kelas 6)", angka(AIR6["n"]), angka(AIR6["mean"], 3), angka(AIR6["median"], 3)]], 10)
L.garis(XT, y + 4, L.xk, y + 4); y += 6.5
L.teks("PERHITUNGAN", x, y, w, 4, 8, True)
L.teks("NDVI = (B8 − B4) / (B8 + B4), dengan B8 = inframerah dekat dan B4 = merah.\n"
       "Nilai NDVI perairan dihitung dan dicatat pada tabel, tetapi di peta ditutup satu warna air dengan masker SCL (Scene Classification Layer) "
       "bawaan produk, karena NDVI tidak bermakna sebagai ukuran vegetasi di permukaan air.", x, y + 5.5, w, 24, 8)

L.judul(JUDUL, "Sekitar Parapat, Provinsi Sumatera Utara, 2025", "Peta 4.8", 34, 12.5)
L.skala(peta[0], SKALA, 1, 5, ["Kedua panel memakai skala dan cakupan yang sama.", "Proyeksi: Transverse Mercator, UTM Zona 47 Utara",
        "Datum: WGS 84 (EPSG:32647)", "Grid: UTM 2.000 m (garis) dan geografis 2′ (tik biru)", "Arah utara: utara grid UTM"], 44)
L.diagram(99, nas, reg, ne, (98.2, 2.1, 99.9, 3.3), peta[0])
L.uraian("SUMBER DATA", 45, [
    "1. Citra: Copernicus Sentinel-2 L2A melalui Earth Search (Element 84). Contains modified Copernicus Sentinel data [2025].",
    "2. Jalan, tepi danau, toponim: Rupabumi Indonesia 1:50.000, Badan Informasi Geospasial (BIG).",
    f"3. {BATAS_BIG}. {AKSES}", "4. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 8)
L.uraian("CATATAN", L.BAWAH - L.y, [
    "• Area kajian adalah persegi panjang di sekitar Parapat, bukan seluruh danau atau batas wilayah.",
    "• Satu waktu perekaman: bukan bukti tren, kesehatan vegetasi, atau kualitas air.",
    "• Tepi danau RBI dapat berbeda dari tepi air pada citra karena beda waktu dan skala.",
    "• Bukan rujukan resmi batas wilayah.", TATA], 8, True)
L.simpan(os.path.join(PROYEK, "Danau-Toba-SNI.qgz"), os.path.join(KELUAR, "Danau-Toba-Layout"))
print("skala:", [m.scale() for m in peta], kelas_jalan); sys.stdout.flush(); os._exit(0)
