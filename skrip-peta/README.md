# Skrip tata letak peta

Skrip pembuat peta A3 studi kasus dengan QGIS 4.4 (PyQGIS). Tata letak mengacu pada SNI 19-6727-2002, disesuaikan untuk peta tematik; bukan pernyataan kesesuaian atau sertifikasi SNI. Skrip hanya mengatur penyajian. Data analisis dan angka hasil tidak diubah, dan angka pada peta diperiksa terhadap CSV/JSON studi kasus saat peta dibuat.

| Berkas | Fungsi |
|---|---|
| `sni_layout.py` | Modul bersama: bingkai, kolom informasi tepi, grid, simbol, legenda, diagram lokasi, ekspor |
| `peta_borobudur.py` | Peta 1.8, skala 1:20.000, EPSG:32749 |
| `peta_mandalika.py` | Peta 5.8, dua panel, skala 1:75.000, EPSG:32750 |
| `unduh_rbi.py` | Mengunduh data dasar satu studi kasus dari layanan BIG |
| `unduh_inset.py` | Mengunduh batas kabupaten/kota untuk diagram lokasi |

## Sumber data dasar (diakses 22 Desember 2026)
- Jalan, sungai, garis pantai, permukiman, dan toponim: Rupabumi Indonesia 1:25.000, Badan Informasi Geospasial (BIG), https://geoservices.big.go.id/rbi/rest/services/BASEMAP/Rupabumi_Indonesia/MapServer
- Batas wilayah administrasi: BIG, edisi Juni 2026, https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH (batas desa sebagian indikatif; bukan rujukan resmi batas)
- Negara lain pada diagram lokasi: Natural Earth (domain publik)

Data BIG tidak disertakan di repositori ini karena ketentuan redistribusinya belum dipastikan. Unduh langsung dari layanan BIG dengan `unduh_rbi.py` dan `unduh_inset.py`.

## Menjalankan
Skrip mengikuti susunan folder kerja penulis: skrip di `QGIS/_sni/`, data di `QGIS/BAB xx/Subbab x.8/`, dan hasil ekspor di `Layout/BAB xx/Subbab x.8/`. Jalankan dengan Python bawaan QGIS; argumen pertama yang opsional adalah folder keluaran lain.
