"""Bab 3.8 - Titik daya tarik wisata SISParnas di Kabupaten Ciamis dan Pangandaran (A3, 1:400.000)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ciamis_dasar import *

JUDUL = "Daya Tarik Wisata di Kabupaten Ciamis dan Pangandaran"
D, KELUAR, PROYEK, app, p, crs = siapkan("BAB 03", "Subbab 3.8", 32749, JUDUL)
T, dtw, _b, R = baca(D); assert R == {"Ciamis": 31, "Pangandaran": 61}
WARNA = {"Ciamis": "#1f5fa8", "Pangandaran": "#c8102e"}
akar = QgsRuleBasedRenderer.Rule(None)
for k in KAB:
    akar.appendChild(QgsRuleBasedRenderer.Rule(QgsMarkerSymbol.createSimple({"name": "circle" if k == "Ciamis" else "square", "color": WARNA[k], "outline_color": "#ffffff", "outline_width": "0.2",
                     "size": "2" if k == "Ciamis" else "1.8"}), 0, 0, f"\"kabupaten\"='{k}'", f"DTW di Kabupaten {k} ({R[k]} titik)"))
dtw.setRenderer(QgsRuleBasedRenderer(akar))
daftar = ",".join(f"'{b['sisparnas_id']}'" for b in T)
labeli(dtw, f"array_find(array({daftar}),\"sisparnas_id\")+1", fmt(7, True, warna="#111111", halo=0.5), P.AroundPoint, 10, 0.4, z=9, semua=True)
s = dtw.labeling().settings()
g = QgsSimpleLineCallout(); g.setEnabled(True); g.setLineSymbol(garis("#333333", 0.12)); g.setMinimumLength(0.9); g.setMinimumLengthUnit(MM); s.setCallout(g)
dtw.setLabeling(QgsVectorLayerSimpleLabeling(s))
cakupan, atas, B, bawah = dasar(crs)
nas, reg, ne = layer_inset("Jawa Barat", KAB)
p.addMapLayers([dtw] + atas + bawah + [nas, reg, ne])

L = Lembar(p, "Daya Tarik Wisata Ciamis dan Pangandaran (A3)")
X = L.KIRI + 8.5
L.teks("SEBARAN TITIK DAYA TARIK WISATA (DTW) TERCATAT PADA SISPARNAS", X, L.ATAS + 1.3, W, 4.5, 9, True)
m = L.peta(X, L.ATAS + 12.5, W, H, [dtw] + atas + bawah, cakupan, SKALA, crs, AIR, "Peta utama")
L.grid(m, 10000, 10)
xs = X + W + 8.5; L.garis(xs, L.ATAS, xs, L.BAWAH)
x, y, w = xs + 3, L.ATAS + 2, L.xk - xs - 5
L.teks("LEGENDA", x, y, w, 4, 8, True)
L.legenda(x, y + 3, w, [("Tema (nomor sesuai daftar)", [dtw])])
L.legenda(x, y + 20, 46, [("Batas administrasi", [B["batas"]])], simbol=(12, 3.4))
L.daftar(x, y + 44, 46, [("#fdfaf0", "Wilayah kajian")])
L.legenda(x + 54, y + 20, 46, [("Peta dasar", [B["jalan"], B["rel"], B["sungai"], B["besar"], B["pantai"]])])
yb = y + 53; L.garis(xs, yb, L.xk, yb)
L.teks("DAFTAR DAYA TARIK WISATA", x, yb + 2, w, 4, 8, True)
y0, t, xx, yy = yb + 7.5, 3.85, x, yb + 7.5
for i, b in enumerate(T):
    n, baris = rapi(b["nama"]), 1
    baris = 1 if "Rumah Nenek" in n else -(-len(n) // 33)
    if i in (0, R["Ciamis"]):
        if i: yy += 1.5
        L.teks(f"Kabupaten {b['kabupaten']} ({R[b['kabupaten']]})", xx, yy, 48, t, 7.5, True); yy += t + 0.3
    if yy + baris * t > L.BAWAH - 2: xx, yy = x + 49.5, y0
    L.teks(str(i + 1), xx, yy, 4.5, t, 7, True, "kanan"); L.teks(n, xx + 6, yy, 42.5, baris * t, 7); yy += (baris - 1) * 3 + t
lembar(L, JUDUL, "Provinsi Jawa Barat, data diakses 19 Desember 2026", "Peta 3.8", m, (nas, reg, ne), [
    "1. Titik DTW: Sistem Informasi Kepariwisataan Nasional (SISParnas), Kementerian Pariwisata, diakses 19 Desember 2026.",
    f"2. Jalan, rel, sungai, garis pantai, toponim: {BIG25}, disaring.", f"3. {BATAS_BIG}. {AKSES}", "4. Diagram lokasi: BIG (digeneralisasi) dan Natural Earth."], [
    "• Peta memuat 92 dari 111 rekaman, yaitu titik yang berada di dalam batas kedua kabupaten.",
    "• Ketelitian posisi titik belum diuji di lapangan; jumlah titik bukan jumlah kunjungan atau mutu daya tarik.",
    "• Ejaan nama mengikuti sumber; huruf kapital dirapikan.", "• Bukan rujukan resmi batas wilayah.", TATA])
L.simpan(os.path.join(PROYEK, "DTW-Ciamis-Pangandaran-SNI.qgz"), os.path.join(KELUAR, "Layout"))
print("skala:", m.scale()); sys.stdout.flush(); os._exit(0)
