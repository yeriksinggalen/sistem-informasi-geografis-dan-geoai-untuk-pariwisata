"""Bab 5.8 - Tutupan lahan dan kemiringan permukaan Mandalika (A3, dua panel, 1:75.000)."""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *

D = os.path.normpath(os.path.join(SINI, "..", "BAB 05", "Subbab 5.8"))
KELUAR = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(SINI, "..", "..", "Layout", "BAB 05", "Subbab 5.8"))
PROYEK = sys.argv[1] if len(sys.argv) > 1 else D
RBI, SKALA = os.path.join(D, "Mandalika-RBI.gpkg"), 75000
app, p = mulai()
crs = QgsCoordinateReferenceSystem.fromEpsgId(32750)
p.setCrs(crs); p.setTitle("Tutupan lahan dan kemiringan permukaan Mandalika")
R = json.load(open(os.path.join(D, "Ringkasan.json")))
T = list(csv.DictReader(open(os.path.join(D, "Tabulasi-silang.csv"))))
KEL = {1: ("0–5°", "#8fbf8f"), 2: (">5–15°", "#f3d07c"), 3: (">15°", "#b5653a")}
LS = ("slope_0_5_ha", "slope_5_15_ha", "slope_gt15_ha")
total = sum(float(b["total_valid_land_ha"]) for b in T)
assert abs(total - R["valid_land_ha"]) < 0.01                      # CSV = JSON
for i, k in enumerate(LS, 1):
    assert abs(sum(float(b[k]) for b in T) / total * 100 - R["classes"][str(i)]["pct"]) < 0.01

# --- tema (raster asli, tetangga terdekat; tidak diolah)
kode = [k for k in R["landcover_codes"] if k]
lahan = palet(raster(os.path.join(D, "Mandalika-LandCover30m.tif"), "Tutupan lahan 2021"), {k: WORLDCOVER[k] for k in kode})
air = palet(raster(os.path.join(D, "Mandalika-LandCover30m.tif"), "Perairan (WorldCover)"), {80: WORLDCOVER[80]})
lereng = palet(raster(os.path.join(D, "Mandalika-SlopeClasses.tif"), "Kelas kemiringan"), KEL)
cakupan = lahan.extent()
W, H = cakupan.width() / SKALA * 1000, cakupan.height() / SKALA * 1000   # 147,2 x 118,4 mm: seluruh ROI

# --- peta dasar
pantai = vektor(RBI, "garis_pantai", "Garis pantai"); pantai.setRenderer(QgsSingleSymbolRenderer(garis("#0f4c81", 0.35)))
sungai = vektor(RBI, "sungai_garis", "Sungai", "\"REMARK\" <> 'Alur Sungai'"); sungai.setRenderer(QgsSingleSymbolRenderer(garis(AIR_GARIS, 0.25)))
jalan, kelas_jalan = layer_jalan(RBI, cakupan, crs, 0.9, tanpa=("Jalan setapak",))
batas = layer_batas(RBI, cakupan, crs)
P = Qgis.LabelPlacement
desa = vektor(RBI, "area_desa", "Nama desa"); desa.setRenderer(QgsNullSymbolRenderer())
labeli(desa, "\"NAMOBJ\"", fmt(8.5, True, warna="#1f1f1f", halo=0.8), P.Horizontal, 8)
kec = vektor(RBI, "area_kec", "Nama kecamatan"); kec.setRenderer(QgsNullSymbolRenderer())
f = fmt(10.5, True, warna="#4a4a4a", halo=0.9); q = f.font(); q.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2.5); f.setFont(q)
labeli(kec, "upper(\"NAMOBJ\")", f, P.Horizontal, 6)
teluk = vektor(RBI, "toponim", "Nama perairan", "gid IN (SELECT min(gid) FROM toponim WHERE REMARK='Teluk' GROUP BY NAMOBJ)")
teluk.setRenderer(QgsNullSymbolRenderer())
labeli(teluk, "title(\"NAMOBJ\")", fmt(9, False, True, AIR_TEKS, SERIF, 0.6), P.OverPoint, 9, kuadran=Qgis.LabelQuadrantPosition.Above, semua=True)
st = teluk.labeling().settings(); st.yOffset, st.offsetUnits = -2.5, MM; teluk.setLabeling(QgsVectorLayerSimpleLabeling(st))
labeli(sungai, "CASE WHEN trim(\"NAMOBJ\")<>'' THEN title(\"NAMOBJ\") END", fmt(7.5, False, True, AIR_TEKS, SERIF, 0.6), P.Curved, 3, 0.4, ulang=120)
nas, reg, ne = layer_inset("Nusa Tenggara Barat", "Lombok Tengah")
dasar = [desa, kec, teluk, batas, jalan, pantai, sungai]
p.addMapLayers(dasar + [lahan, lereng, air, nas, reg, ne])

# --- lembar: dua panel bertumpuk, keterangan tiap panel di sampingnya
TANPA = "#bdbdbd"
L = Lembar(p, "Tutupan Lahan dan Kemiringan Mandalika (A3)")
X, TP = L.KIRI + 8.5, 139.5                 # tepi kiri panel; tinggi satu panel
peta = []
for i, (jdl, lay) in enumerate([("A.  TUTUPAN LAHAN 2021", [lahan]), ("B.  KEMIRINGAN PERMUKAAN (DSM 30 m)", [lereng, air])]):
    y0 = L.ATAS + i * TP
    L.teks(jdl, X, y0 + 1.4, W, 4.5, 9, True)
    m = L.peta(X, y0 + 13, W, H, dasar + lay, cakupan, SKALA, crs, TANPA, f"Panel {'AB'[i]}")
    L.grid(m, 2000, 2); peta.append(m)
XT = X + W + 8.5
L.garis(L.KIRI, L.ATAS + TP, L.xk, L.ATAS + TP); L.garis(XT, L.ATAS, XT, L.BAWAH)
x, w = XT + 4, L.xk - XT - 8

y = L.ATAS + 2
L.teks("KETERANGAN PANEL A: KELAS ESA WORLDCOVER 2021", x, y, w, 4, 8, True)
baris = [[b["kelas_tutupan_2021"], angka(float(b["total_valid_land_ha"]), 2), angka(float(b["total_valid_land_ha"]) / total * 100, 1)] for b in T]
warna = [WORLDCOVER[int(b["class_code"])][1] for b in T]
y = L.tabel(x, y + 5.5, [("Kelas tutupan lahan", w - 56, "kiri"), ("Luas (ha)", 28, "kanan"), ("% daratan", 28, "kanan")],
            baris + [["Jumlah daratan valid", angka(total, 2), "100,0"]], 5.7, contoh=warna, total=True)
def kotak_ket(y, pasangan):
    xx = x + 1
    for wn, tx, lb in pasangan:
        L.kotak(xx, y + 0.8, 6.5, 3, wn, "#555555", 0.1); L.teks(tx, xx + 8, y, lb - 8, 4.6, 7.5, tegak="tengah"); xx += lb
kotak_ket(y + 1.5, [(WORLDCOVER[80][1], "Perairan (tidak dihitung)", 48), (TANPA, "Tanpa data (tepi grid)", 48)])
y += 12
L.teks("LUAS KELAS TUTUPAN LAHAN MENURUT KEMIRINGAN (ha)", x, y, w, 4, 8, True)
k = (w - 40) / 3
bs = [[b["kelas_tutupan_2021"]] + [angka(float(b[c]), 2) for c in LS] for b in T]
bs.append(["Jumlah"] + [angka(sum(float(b[c]) for b in T), 2) for c in LS])
y = L.tabel(x, y + 5.5, [("Kelas", 40, "kiri")] + [(KEL[i][0], k, "kanan") for i in (1, 2, 3)], bs, 5.7, total=True)
assert y < L.ATAS + TP

y = L.ATAS + TP + 2
L.teks("KETERANGAN PANEL B: KELAS KEMIRINGAN EKSPLORATIF", x, y, w, 4, 8, True)
b3 = [[KEL[i][0], angka(sum(float(b[LS[i - 1]]) for b in T), 2), angka(R["classes"][str(i)]["pct"], 1)] for i in (1, 2, 3)]
y = L.tabel(x, y + 5.5, [("Kemiringan", w - 56, "kiri"), ("Luas (ha)", 28, "kanan"), ("% daratan", 28, "kanan")],
            b3 + [["Jumlah daratan valid", angka(total, 2), "100,0"]], 5, contoh=[KEL[i][1] for i in (1, 2, 3)], total=True)
kotak_ket(y + 1.5, [(WORLDCOVER[80][1], "Perairan (tidak dihitung)", 48), (TANPA, "Tanpa data (tepi grid)", 48)])
y += 11
L.teks("DIAGRAM LOKASI", x, y, w, 4, 8, True)
c4 = QgsCoordinateReferenceSystem.fromEpsgId(4326)
L.inset(x, y + 5.5, w, 46, [nas, ne], QgsRectangle(94.5, -11.5, 141.5, 6.5), c4, peta[0], "titik", "Diagram Indonesia")
L.inset(x, y + 53, w, L.BAWAH - 3 - y - 53, [reg], QgsRectangle(115.7, -9.0, 117.0, -8.4), c4, peta[0], "kotak", "Diagram kabupaten")

# --- kolom informasi tepi
L.judul("Tutupan Lahan dan Kemiringan Permukaan Kawasan Mandalika", "Kabupaten Lombok Tengah, Provinsi Nusa Tenggara Barat, 2021", "Peta 5.8", 38)
L.skala(peta[0], SKALA, 1, 4, ["Kedua panel memakai skala dan cakupan yang sama.", "Proyeksi: Transverse Mercator, UTM Zona 50 Selatan",
        "Datum: WGS 84 (EPSG:32750)", "Grid: UTM 2.000 m (garis) dan geografis 2′ (tik biru)", "Arah utara: utara grid UTM"], 46)
x, y, w = L.blok(41, "LEGENDA PETA DASAR")
L.legenda(x, y - 2, 43, [("Perhubungan", [jalan]), ("Batas administrasi", [batas])])
L.legenda(x + 48, y - 2, 41, [("Perairan", [pantai, sungai])])
x, y, w = L.blok(74, "SUMBER DATA")
L.teks("1. Tutupan lahan: ESA WorldCover 10 m 2021 v200 (CC BY 4.0), disejajarkan ke grid 30 m. © ESA WorldCover project 2021 / Contains modified "
       "Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.\n"
       "2. Kemiringan: Copernicus GLO-30 DSM. Produced using Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH "
       "2014–2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.\n"
       "3. Jalan, sungai, garis pantai, nama teluk: Rupabumi Indonesia 1:25.000, Badan Informasi Geospasial (BIG).\n"
       "4. Batas dan nama wilayah: BIG, edisi Juni 2026 (batas desa sebagian indikatif).\n"
       "5. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth.\n"
       "Data BIG diakses 22 Desember 2026.", x, y - 0.6, w, 66, 8)
x, y, w = L.blok(L.BAWAH - L.y, "CATATAN")
L.teks("• Cakupan peta adalah persegi panjang kajian, bukan batas resmi KEK Mandalika.\n"
       "• Kelas kemiringan bersifat eksploratif, bukan baku kesesuaian lahan atau dasar zonasi.\n"
       "• DSM memuat bangunan dan vegetasi, bukan permukaan tanah murni.\n"
       "• Kelas tutupan lahan adalah kelas ESA WorldCover. Perairan dan area tanpa data tidak dihitung.\n"
       "• Batas wilayah pada peta ini bukan rujukan resmi.\n"
       "• Tata letak mengacu pada SNI 19-6727-2002 (disesuaikan untuk peta tematik).", x, y - 0.6, w, 62, 8)
L.teks(f"Penyusun: {PENYUSUN} · 2026", x, L.BAWAH - 6.5, w, 4, 7, True)

L.simpan(os.path.join(PROYEK, "Mandalika-SNI.qgz"), os.path.join(KELUAR, "Mandalika-Layout"))
print("skala:", [m.scale() for m in peta], "jalan:", kelas_jalan); sys.stdout.flush(); os._exit(0)
