"""Bab 10.8 - Labuan Bajo 27 Agustus 2020 dan 5 September 2025: lembar NDVI dan lembar RGB (A3, tiga panel, 1:90.000)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sni_layout import *
from osgeo import gdal
import numpy as np
gdal.UseExceptions()

D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 10", "Subbab 10.8", 32750, "Labuan Bajo 2020 dan 2025")
OSM, RBI, SKALA = os.path.join(D, "Labuan-Bajo-OSM.gpkg"), os.path.join(D, "Labuan-Bajo-RBI.gpkg"), 90000
P, Q = Qgis.LabelPlacement, Qgis.LabelQuadrantPosition

# --- angka lembar = JSON = raster hasil
R = json.load(open(os.path.join(D, "Ringkasan.json"))); C = R["comparison"]
baca = lambda n: gdal.Open(os.path.join(D, n + ".tif")).ReadAsArray()
a, b, d, k = (baca(n) for n in ("NDVI-2020", "NDVI-2025", "NDVI-difference", "NDVI-change-class"))
sah = k > 0
assert sah.sum() == C["common_land_valid_count"] and k.size == C["total_pixels"] and ((a > -9999) == sah).all() and ((b > -9999) == sah).all()
assert abs(np.median(a[sah]) - R["2020"]["common_land_median_ndvi"]) < 1e-6 and abs(np.median(b[sah]) - R["2025"]["common_land_median_ndvi"]) < 1e-6
assert abs(np.median(d[sah]) - C["median_pixel_delta"]) < 1e-6 and np.allclose(d[sah], (b - a)[sah], atol=1e-5)
for i, uji in ((1, d < -0.1), (3, d > 0.1)):
    assert ((uji & sah) == (k == i)).all()
for i in "123":
    assert (k == int(i)).sum() == C["class_counts"][i] and abs(C["class_counts"][i] / sah.sum() * 100 - C["class_pct"][i]) < 1e-6

# --- lapisan bersama
TANPA = "#d9d9d9"
NDVI = [(0, "#b7a58c", "< 0"), (0.2, "#e9d9b0", "0 sampai 0,2"), (0.4, "#cddd86", ">0,2 sampai 0,4"), (0.6, "#74ad52", ">0,4 sampai 0,6"), (None, "#1d5a34", "> 0,6")]
UBAH = {1: ("Turun lebih dari 0,10", "#e07b1a"), 2: ("Tetap (−0,10 sampai +0,10)", "#efe9db"), 3: ("Naik lebih dari 0,10", "#6b3fa0")}
ndvi = {t: kelas_nilai(raster(os.path.join(D, f"NDVI-{t}.tif"), f"NDVI {t}"), NDVI) for t in ("2020", "2025")}
rgb = {t: raster(os.path.join(D, f"RGB-{t}.tif"), f"Warna alami {t}") for t in ("2020", "2025")}
ubah = palet(raster(os.path.join(D, "NDVI-change-class.tif"), "Perubahan NDVI"), UBAH)
air = [palet(raster(os.path.join(D, f"{t}-scl.tif"), f"Perairan {t}"), {6: ("Perairan", AIR)}) for t in ("2020", "2025")]
cakupan = ubah.extent()
W, H = cakupan.width() / SKALA * 1000, cakupan.height() / SKALA * 1000  # seluruh cakupan data

pantai = layer_pantai(RBI, 0.18, [1])  # gid 1: garis tertutup 25 ha di laut, seluruhnya perairan pada citra 2025
jalan = vektor(OSM, "jalan", "Jalan utama", "\"REMARK\" IN ('Jalan Arteri','Jalan Kolektor')")
jalan.setRenderer(QgsSingleSymbolRenderer(jalan_simbol("#ffffff", 0.22, "#222222", 0.1, 1)))
landasan = vektor(OSM, "landasan", "Landasan pacu"); landasan.setRenderer(QgsSingleSymbolRenderer(garis("#111111", 0.9, ujung="flat")))
kota = titik_nama(RBI, "Ibu kota kabupaten", [("Labuanbajo", 119.8849, -8.4985, "kiri", "Labuan Bajo")],
                  {"name": "circle", "color": "#111111", "outline_color": "#ffffff", "outline_width": "0.35", "size": "2.2"}, fmt(9, True, warna="#111111", halo=0.8))
tempat = titik_nama(RBI, "Nama tempat", [("Lapangan  Terbang Komodo", 119.89, -8.4858, "kanan", "Bandara Komodo"), ("Bukit Batucermin", 119.8945, -8.4748, "kanan", "Batu Cermin"),
    ("Waicicu", 119.8725, -8.4578, "kanan"), ("Gorontalo", 119.8691, -8.524, "kanan")], None, fmt(7.5, warna="#111111", halo=0.75))
pulau = titik_nama(RBI, "Nama pulau", [("Pulau Kelapa", 119.8554, -8.4858, "atas"), ("Pulau Bajo", 119.8668, -8.487, "bawah"), ("Pulau Monyet", 119.8695, -8.4955, "kiri"),
    ("Pulau Kukusan Besar", 119.8648, -8.4675, "kiri"), ("Pulau Seture", 119.8462, -8.489, "bawah kanan"), ("Pulau Intan", 119.8454, -8.4433, "kanan")],
    None, fmt(7.5, True, warna="#222222", halo=0.75), layer="toponim_pulau")
nas, reg, ne = layer_inset("Nusa Tenggara Timur", "Manggarai Barat")
atas = [kota, tempat, pulau, landasan, jalan, pantai]
p.addMapLayers(atas + list(ndvi.values()) + list(rgb.values()) + [ubah] + air + [nas, reg, ne])

TGL = {"2020": "27 AGUSTUS 2020", "2025": "5 SEPTEMBER 2025"}
p3, p2 = (lambda v: angka(v, 3)), (lambda v: angka(v, 2) + "%")
def lembar(jenis, judul, nomor, nama):
    L = Lembar(p, f"{judul} (A3)")
    awal = "NDVI" if jenis == "NDVI" else "WARNA ALAMI"
    isi = [(f"{awal}, {TGL[t]}", (ndvi if jenis == "NDVI" else rgb)[t]) for t in TGL] + [("SELISIH NDVI 2025 − 2020", ubah)]
    peta, TP, LP = [], 139.5, W + 15.5
    for n, (j, r) in enumerate(isi):
        xp, y0 = L.KIRI + 8.5 + (n % 2) * LP, L.ATAS + (n // 2) * TP
        L.teks(f"{'ABC'[n]}.  {j}", xp, y0 + 1.3, W, 4.5, 9, True)
        m = L.peta(xp, y0 + 12.5, W, H, (atas[:3] + [jalan, r] if r in rgb.values() else atas + [r] + air), cakupan, SKALA, crs, TANPA, f"Panel {'ABC'[n]}")
        L.grid(m, 2000, 2); peta.append(m)
    xs, xt = L.KIRI + 2 * LP + 1, L.KIRI + LP + 1
    L.garis(L.KIRI, L.ATAS + TP, L.xk, L.ATAS + TP); L.garis(xs, L.ATAS, xs, L.ATAS + TP); L.garis(xt, L.ATAS + TP, xt, L.BAWAH)
    # kanan atas: legenda
    x, w, y = xs + 4, L.xk - xs - 8, L.ATAS + 2
    L.teks("LEGENDA", x, y, w, 4, 8, True); y += 7
    if jenis == "NDVI":
        L.teks("Panel A dan B: nilai NDVI", x, y, w, 4, 7.5, True)
        y = L.daftar(x, y + 5, w, [(c, n) for _, c, n in NDVI], 5.6) + 3
    L.teks("Panel C: perubahan NDVI", x, y, w, 4, 7.5, True)
    y = L.daftar(x, y + 5, w, [(c, n) for n, c in UBAH.values()], 5.6) + 3
    L.teks("Semua panel" if jenis == "NDVI" else "Panel C", x, y, w, 4, 7.5, True)
    y = L.daftar(x, y + 5, w, [(AIR, "Perairan (tidak dihitung)"), (TANPA, "Awan, bayangan, atau tidak valid")], 5.6)
    L.legenda(x, y + 1, w, [("Peta dasar", [kota, jalan, landasan, pantai])])
    if jenis != "NDVI":
        L.teks("CARA MEMBACA PANEL A DAN B", x, L.ATAS + 87, w, 4, 8, True)
        L.teks("Citra ditampilkan mendekati warna yang dilihat mata (kanal merah B4, hijau B3, biru B2) dengan peregangan yang sama pada kedua tanggal. "
               "Hijau tua umumnya vegetasi rapat, cokelat lahan kering atau terbuka, putih terang bangunan, jalan, atau awan. Awan sengaja tidak dihapus dari panel A dan B.",
               x, L.ATAS + 93, w, 44, 8)
    # kanan bawah: tabel
    x, w, y = xt + 5, L.xk - xt - 10, L.ATAS + TP + 3
    L.teks("PERUBAHAN NDVI PADA PIKSEL DARAT YANG VALID PADA KEDUA TANGGAL", x, y, w, 4, 8, True)
    y = L.tabel(x, y + 5.5, [("Kelas perubahan (2025 − 2020)", w - 105, "kiri"), ("Selisih NDVI", 40, "kiri"), ("Piksel", 32, "kanan"), ("Bagian", 33, "kanan")],
                [[UBAH[i][0], t, angka(C["class_counts"][str(i)]), p2(C["class_pct"][str(i)])] for i, t in ((1, "< −0,10"), (2, "−0,10 sampai +0,10"), (3, "> +0,10"))]
                + [["Jumlah pasangan piksel", "", angka(C["common_land_valid_count"]), "100%"]], 7, 8, contoh=[UBAH[i][1] for i in (1, 2, 3)], total=True)
    L.teks(f"Pasangan piksel mencakup {p2(C['common_land_valid_pct_full_roi'])} dari seluruh jendela kajian; sisanya terutama perairan.", x, y + 1.5, w, 4, 7.5)
    y += 12
    L.teks("CITRA DAN NILAI TENGAH NDVI", x, y, w, 4, 8, True)
    y = L.tabel(x, y + 5.5, [("Tanggal", 45, "kiri"), ("Satelit", 35, "kiri"), ("Piksel valid di jendela", w - 125, "kanan"), ("Median NDVI darat", 45, "kanan")],
                [[TGL[t].title(), {"S2B": "Sentinel-2B", "S2C": "Sentinel-2C"}[R[t]["id"][:3]], p2(R[t]["local_valid_pct"]), angka(R[t]["common_land_median_ndvi"], 4)] for t in TGL], 7, 8)
    L.teks(f"Median selisih tiap pasangan piksel: +{angka(C['median_pixel_delta'], 4)}. Nilai ini bukan selisih kedua median.", x, y + 1.5, w, 4, 7.5)
    y += 12
    L.teks("CARA MEMBACA", x, y, w, 4, 8, True)
    L.teks("NDVI = (B8 − B4) / (B8 + B4). Makin tinggi nilainya, makin rapat dan hijau vegetasinya. Panel C membandingkan nilai pada titik yang sama: ungu berarti lebih hijau pada 2025, "
           "jingga berarti kurang hijau. Ambang ±0,10 adalah aturan analisis pada studi kasus ini, bukan kelas ekologi baku.", x, y + 5.5, w, 20, 8)
    # kolom informasi
    L.judul(judul, "Kabupaten Manggarai Barat, Nusa Tenggara Timur", nomor, 32)
    L.skala(peta[0], SKALA, 1, 5, ["Ketiga panel memakai skala dan cakupan yang sama.", "Proyeksi: Transverse Mercator, UTM Zona 50 Selatan",
            "Datum: WGS 84 (EPSG:32750)", "Grid: UTM 2.000 m (garis) dan geografis 2′ (tik biru)", "Arah utara: utara grid UTM"], 44)
    L.diagram(90, nas, reg, ne, (118.7, -9.1, 121.0, -8.0), peta[0])
    L.uraian("SUMBER DATA", 47, [
        "1. Citra: Copernicus Sentinel-2 L2A melalui Earth Search (Element 84), 10 m. Contains modified Copernicus Sentinel data [2020, 2025].",
        "2. Jalan utama dan landasan: © kontributor OpenStreetMap (ODbL), data 22 Desember 2026.",
        f"3. Garis pantai dan toponim: {BIG25}. {AKSES}", "4. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], 7.5)
    L.uraian("CATATAN", L.BAWAH - L.y, ["* Garis putus-putus di laut berasal dari RBI, yang tidak menyebut jenisnya. Pada citra tampak sebagai perairan dangkal, bukan daratan."] + [
        "• Dua tanggal pengamatan bukan bukti tren atau perubahan permanen. Musim, kelembapan, atmosfer, dan perbedaan sensor ikut memengaruhi nilai.",
        "• Peta tidak menunjukkan penyebab perubahan, termasuk pariwisata.",
        "• Jendela kajian bukan batas administrasi.", TATA], 7.5, True)
    L.simpan(os.path.join(PROYEK, "Labuan-Bajo-SNI.qgz"), os.path.join(KELUAR, nama), os.path.join(PROYEK, nama + "-SNI.qpt"))
    return [m.scale() for m in peta]

s1 = lembar("NDVI", "Indeks Vegetasi Labuan Bajo 2020 dan 2025", "Peta 10.8a", "Labuan-Bajo-NDVI")
s2 = lembar("RGB", "Citra Warna Alami Labuan Bajo 2020 dan 2025", "Peta 10.8b", "Labuan-Bajo-RGB")
print("skala:", s1, s2); sys.stdout.flush(); os._exit(0)
