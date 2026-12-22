# Subbab 14.8 — Dashboard GeoAI destinasi, Denpasar
Dashboard WebGIS statis, nyata dan interaktif yang mengintegrasikan hasil QGIS studi kasus 6.8. Tidak ada server, API eksternal, model AI baru, atau data sintetis. Buka index.html; semua fungsi eksplorasi bekerja luring. Peta berbasis vektor EPSG:32750 (UTM 50S), bukan tile citra satelit.
 
## Data
53 DTW resmi (seluruh koordinat unik dalam ketelitian milimeter). Overlay batas RTRW mengidentifikasi 52 DTW dalam kota, 1 di luar (Estuari Dam Tukad Badung); Selatan 24, Timur 18, Utara 6, Barat 4. KDE memakai hanya 52 titik dalam batas dengan bandwidth Gaussian 1 km, ukuran grid 250 m, tanpa koreksi tepi. Maksimum 1,454450 titik/km². Grid asli, bukan hasil interpolasi ulang dashboard. Pemilihan kecamatan dan pencarian hanya mengubah titik serta daftar; KDE tetap menggambarkan seluruh kota.

Dataset DTW: penetapan Keputusan Wali Kota 188.45/966/HK/2020.
https://satudata.denpasarkota.go.id/dataset/sebaran-daya-tarik-wisata-di-kota-denpasar/resource/c67bff74-cec9-490a-9d85-6b61c690645c
Batas RTRW: publikasi 10 November 2022.
https://satudata.denpasarkota.go.id/dataset/batas-administrasi-rtrw-kota-denpasar/resource/04e4e582-6ec3-4115-8eda-56bcc78a9f04
Keduanya berlabel Other (Public Domain) pada metadata sumber. Atribusi sumber dipertahankan. CSV bersih dan data JS diturunkan dari QGIS; ZIP asli ada melalui tautan penyedia.

## Penggunaan
- Pilih kecamatan/status atau batang grafik; cari nama/alamat.
- Klik titik atau entri daftar untuk melihat nama, alamat, status batas dan koordinat WGS84.
- Aktif/nonaktif KDE, tampil/sembunyi titik, zoom dan reset peta. Klik unduh CSV untuk data asli dan ringkasan.
- Data bukan sensus kini, bukan volume kedatangan, pendapatan, kapasitas, kualitas layanan, atau prediksi AI. Jangan menginterpretasi DTW di luar sebagai salah tanpa verifikasi.

## Reproduksi dan pemeriksaan
Kode HTML/CSS/JS mandiri. build_data.py mengonversi GPKG dan raster dari hasil analisis 6.8 menjadi data JS. Jalankan dengan Python yang memiliki GDAL/OGR, misalnya: 
    /usr/bin/python3 build_data.py /lokasi/hasil-6.8
File sumber resmi dan pipeline analisis terpisah di subbab 6.8. Dashboard hanya membaca keluaran yang ada; tidak mengubah data sumber.
Test browser: test_dashboard.py (Playwright Chromium), dengan browser headless terpasang. Artefak screenshot asli terdapat dalam screenshots/ setelah tes lulus. Dashboard diterbitkan setelah pemeriksaan lokal; bukan sertifikasi aksesibilitas.
