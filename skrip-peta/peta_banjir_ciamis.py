"""Bab 13.8 - Penyaringan paparan banjir sungai pada daya tarik wisata Ciamis dan Pangandaran (A3, 1:400.000)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ciamis_dasar import *
from osgeo import gdal
gdal.UseExceptions()

JUDUL = "Penyaringan Paparan Banjir Sungai pada Daya Tarik Wisata"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 13", "Subbab 13.8", 32749, JUDUL)
T, dtw, _b, R = baca(D)
assert R == {"Kedalaman termodelkan": 3, "Perairan permanen": 2, "Piksel meragukan": 2, "Tanpa nilai model": 85}
# --- potongan raster GloFAS: nilai pada ke-92 titik harus sama dengan CSV
F = {k: os.path.join(D, f"GloFAS-{n}.tif") for k, n in (("d", "RP100-kedalaman"), ("p", "perairan-permanen"), ("s", "piksel-meragukan"))}
A = {k: (gdal.Open(f).ReadAsArray(), gdal.Open(f).GetGeoTransform()) for k, f in F.items()}
for b in T:
    v = {k: float(a[int((float(b["latitude"]) - g[3]) / g[5]), int((float(b["longitude"]) - g[0]) / g[1])]) for k, (a, g) in A.items()}
    assert (abs(v["d"] - float(b["depth_m"])) < 1e-6) if b["depth_m"] else v["d"] == -9999, b["nama"]
    assert (v["p"] == 1) == bool(b["perairan_permanen"]) and (v["s"] == 1) == bool(b["flag_spurious"]), b["nama"]
DALAM = [(0.5, "#e6d8f0", "≤ 0,5"), (1, "#c9aee0", ">0,5–1"), (2, "#a47bcb", ">1–2"), (4, "#7440a6", ">2–4"), (None, "#3f1669", "> 4")]
dalam = kelas_nilai(raster(F["d"], "Kedalaman banjir model RP100"), DALAM)
air = palet(raster(F["p"], "Perairan permanen"), {1: ("Perairan permanen (model)", "#4f9fd0")})
ragu = palet(raster(F["s"], "Piksel meragukan"), {1: ("Piksel meragukan", "#f2d08a")})

SIM = {"Kedalaman termodelkan": ("circle", "#c8102e", 3.4), "Perairan permanen": ("square", "#0b4f8a", 3.0), "Piksel meragukan": ("triangle", "#ffd400", 3.8), "Tanpa nilai model": ("circle", "#ffffff", 1.6)}
akar = QgsRuleBasedRenderer.Rule(None)
for k in SIM:
    n, c, u = SIM[k]
    akar.appendChild(QgsRuleBasedRenderer.Rule(QgsMarkerSymbol.createSimple({"name": n, "color": c, "outline_color": "#ffffff" if k in list(SIM)[:2] else "#222222", "outline_width": "0.3", "size": str(u)}),
                     0, 0, f"\"kelas\"='{k}'", f"{k} ({R[k]} titik)"))
for i, a in enumerate(akar.children()): a.symbol().symbolLayer(0).setRenderingPass(4 - i)
r = QgsRuleBasedRenderer(akar); r.setUsingSymbolLevels(True); dtw.setRenderer(r)
KHUSUS = [b for b in T if b["kelas"] != "Tanpa nilai model"]
SISI = {"Makam Nike Ardilla": "atas", "Sanghiyang Permana Balaniksa Kawasen": "atas", "Situs Galuh Salawe": "bawah", "Situs Singaperbangsa": "kanan", "Karangtirta": "bawah",
        "Pacuan Kuda Legok Jawa": "bawah", "Pantai Muaragatah": "bawah kiri"}
Q = {"atas": (1, "'0,-2.1'"), "bawah": (7, "'0,2.1'"), "kanan": (5, "'2.4,0'"), "kiri": (3, "'-2.4,0'"), "bawah kanan": (8, "'-1.6,1.9'"), "bawah kiri": (6, "'1.6,1.9'")}
khusus = QgsVectorLayer(os.path.join(D, "Titik-DTW.geojson"), "Nama titik dengan nilai model", "ogr"); assert khusus.setSubsetString("\"kelas\" <> 'Tanpa nilai model'") and khusus.featureCount() == 7
khusus.setRenderer(QgsNullSymbolRenderer())
kasus = lambda f: "CASE " + " ".join(f"WHEN \"sisparnas_id\"='{b['sisparnas_id']}' THEN {f(b)}" for b in KHUSUS) + " END"
labeli(khusus, kasus(lambda b: "'" + rapi(b["nama"]).replace("Permana ", "Permana|") + "'"), fmt(8, True, warna="#111111", halo=0.8), P.OverPoint, 10, z=9, semua=True, bungkus="|")
s = khusus.labeling().settings(); s.offsetUnits = MM
for pr, i in ((QgsPalLayerSettings.Property.OffsetQuad, 0), (QgsPalLayerSettings.Property.OffsetXY, 1)):
    s.dataDefinedProperties().setProperty(pr, QgsProperty.fromExpression(kasus(lambda b: Q[SISI[rapi(b["nama"])]][i])))
khusus.setLabeling(QgsVectorLayerSimpleLabeling(s))
cakupan, atas, B, bawah = dasar(crs)
assert B["sungai"].renderer().symbol().symbolLayerCount() == 1
model = [air, ragu, dalam]
i = bawah.index(B["sungai"])  # raster model di bawah sungai, di atas warna wilayah
muka = [khusus, dtw] + atas + bawah[:i + 1] + model + bawah[i + 1:]
nas, reg, ne = layer_inset("Jawa Barat", KAB)
p.addMapLayers(muka + [nas, reg, ne])

L = Lembar(p, "Penyaringan Paparan Banjir Sungai (A3)")
X = L.KIRI + 8.5
L.teks("MODEL BAHAYA BANJIR SUNGAI, PERIODE ULANG 100 TAHUN (RP100), DAN TITIK WISATA", X, L.ATAS + 1.3, W + 6, 4.5, 9, True)
m = L.peta(X, L.ATAS + 12.5, W, H, muka, cakupan, SKALA, crs, AIR, "Peta utama")
L.grid(m, 10000, 10)
xs = X + W + 8.5; L.garis(xs, L.ATAS, xs, L.BAWAH)
x, y, w = xs + 3, L.ATAS + 2, L.xk - xs - 6
L.teks("LEGENDA", x, y, w, 4, 8, True)
L.legenda(x, y + 3, w, [("Titik daya tarik wisata menurut nilai model", [dtw])])
L.teks("Kedalaman banjir model (m)", x, y + 32, 46, 4, 7.5, True)
L.daftar(x, y + 37, 46, [(c, n) for _, c, n in DALAM] + [("#4f9fd0", "Perairan permanen (model)"), ("#f2d08a", "Piksel meragukan")], 5)
L.legenda(x + 50, y + 29.5, 46, [("Peta dasar", [B["jalan"], B["rel"], B["sungai"], B["besar"], B["pantai"]])])
L.legenda(x + 50, y + 61, 46, [("Batas administrasi", [B["batas"]])], simbol=(12, 3.4))
y += 84; L.garis(xs, y, L.xk, y)
L.teks("HASIL PENYARINGAN 92 TITIK", x, y + 2, w, 4, 8, True)
y = L.tabel(x, y + 7.5, [("Kelas pada titik", w - 48, "kiri"), ("Ciamis", 15, "kanan"), ("Pangandaran", 20, "kanan"), ("Jumlah", 13, "kanan")],
            [[k] + [str(sum(b["kelas"] == k and b["kabupaten"] == q for b in T)) for q in KAB] + [str(R[k])] for k in SIM]
            + [["Jumlah"] + [str(sum(b["kabupaten"] == q for b in T)) for q in KAB] + ["92"]], 5.6, total=True)
y += 5; L.garis(xs, y, L.xk, y)
L.teks("TUJUH TITIK DENGAN KETERANGAN MODEL", x, y + 2, w, 4, 8, True)
urut = sorted(KHUSUS, key=lambda b: (list(SIM).index(b["kelas"]), -float(b["depth_m"] or 0)))
y = L.tabel(x, y + 7.5, [("Nama", 49, "kiri"), ("Kelas", w - 49 - 17, "kiri"), ("Kedalaman", 17, "kanan")],
            [[rapi(b["nama"]), b["kelas"], angka(float(b["depth_m"]), 2) + " m" if b["kelas"] == "Kedalaman termodelkan" else "–"] for b in urut], 5.6, 7)
L.teks("Nilai pada perairan permanen dan piksel meragukan tidak dibaca sebagai kedalaman banjir.", x, y + 1.2, w, 7, 7)
y += 10; L.garis(xs, y, L.xk, y)
L.teks("CARA MEMBACA", x, y + 2, w, 4, 8, True)
L.teks("RP100 berarti banjir yang peluangnya sekitar 1% dalam satu tahun menurut model, bukan banjir yang terjadi tepat sekali dalam 100 tahun.\n"
       "\"Tanpa nilai model\" berarti piksel di titik itu tidak memuat kedalaman. Artinya bukan aman atau bebas banjir: sungai kecil, genangan hujan, banjir pesisir, dan tsunami tidak termasuk dalam model ini.",
       x, y + 7.5, w, 34, 8)

lembar(L, JUDUL, "Kabupaten Ciamis dan Pangandaran, Jawa Barat", "Peta 13.8", m, (nas, reg, ne), [
    "1. Bahaya banjir: JRC/CEMS GloFAS v2.1.2, RP100, resolusi 3 detik busur (sekitar 90 m), ODbL 1.0.",
    "2. Titik wisata: SISParnas, Kementerian Pariwisata, diakses 19 Desember 2026.",
    f"3. Jalan, rel, sungai, garis pantai, toponim: {BIG25}, disaring.", f"4. {BATAS_BIG}. {AKSES}", "5. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], [
    "• Peta menampilkan hasil model, bukan rekaman kejadian banjir.", "• Tanpa nilai model bukan berarti aman.",
    "• Peta memuat 92 dari 111 rekaman SISParnas. Ketelitian posisi titik belum diuji; hasil satu piksel dapat berubah bila titik bergeser.",
    "• Bukan dasar keputusan keselamatan atau evakuasi.", TATA])
L.simpan(os.path.join(PROYEK, "Banjir-Ciamis-Pangandaran-SNI.qgz"), os.path.join(KELUAR, "Layout"))
print("skala:", m.scale()); sys.stdout.flush(); os._exit(0)
