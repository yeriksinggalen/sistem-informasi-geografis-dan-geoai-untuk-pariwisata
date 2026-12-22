# Studi kasus 4.8 — Pengamatan lingkungan destinasi Danau Toba (analisis awal)

Citra Sentinel-2B L2A asli dari 18 Agustus 2025 digunakan untuk mengamati daratan dan perairan sekitar Parapat, bagian dari Danau Toba di Sumatera Utara. Area analisis adalah persegi panjang 98,87–99,00 BT dan 2,59–2,70 LU; bukan seluruh danau atau batas administratif. Sumber konteks destinasi: https://www.indonesia.travel/id/id/destination/sumatra/north-sumatra/lake-toba .

## Sumber citra dan reproduksibilitas
- STAC Item: S2B_47NMC_20250818_0_L2A; 2025-08-18 03:57:43.809 UTC; https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_47NMC_20250818_0_L2A .
- Koleksi Sentinel-2 L2A: https://github.com/Element84/earth-search ; data COG AWS. Metadata lengkap, URL tiap band dan waktu pengambilan tersedia pada selected-scene.json.
- Contains modified Copernicus Sentinel data [2025]. Ketentuan penggunaan: https://cds.climate.copernicus.eu/licences/ec-sentinel .
- Pemilihan citra mempertimbangkan cakupan ROI dan masker kualitas SCL lokal; persentase awan seluruh tile 8,751% tidak sama dengan kualitas ROI. Citra yang dipilih memiliki 99,65% piksel ROI valid setelah pemeriksaan.
- Catatan radiometrik: metadata STAC menyatakan earthsearch:boa_offset_applied=true meskipun raster:bands.offset=-0.1. COG telah dikoreksi offset; Python hanya mengalikan DN dengan 0,0001 dan tidak mengaplikasikan offset dua kali. Perbedaan metadata didokumentasikan pengelola pada https://github.com/Element84/earth-search/issues/9 . Pengujian offset ganda memberikan piksel valid hanya 6,04% dan reflectance negatif tidak wajar; nilai tersebut **tidak** digunakan.
- Pengolahan: SCL 20 m disejajarkan nearest-neighbor ke grid 10 m. Kelas 4 (vegetasi), 5 (nonvegetasi), dan 6 (air) dipertahankan, dengan DN bukan nol, reflectance nonnegatif dan denominator positif. NDVI=(B8−B4)/(B8+B4); masker tidak dianggap klasifikasi tutupan lahan hasil validasi lapangan.
- Komposit warna alami B4/B3/B2 memakai stretch display 0,02–0,30 dan gamma 1,5. NDVI dari nilai reflektansi, bukan RGB display.

## Ringkasan hasil
Dari 1.757.120 piksel ROI, 1.750.962 valid (99,65%). Median NDVI darat (kelas SCL 4 dan 5) 0,773, median kelas SCL 6 air −0,016. Angka ini satu waktu observasi; bukan bukti perubahan temporal, kesehatan vegetasi, eutrofikasi, kualitas air, atau klasifikasi lapangan keseluruhan destinasi.

## Berkas dan reproduksi
- `Danau-Toba-Layout.png` dan `.pdf`: peta hasil.
- `NDVI-summary.csv` dan `data/NDVI-summary.json`: ringkasan angka.
- `data/NDVI.tif`: NDVI 10 m, EPSG:32647, nilai kosong −9999.
- `data/selected-scene.json` dan `data/scene-selection.json`: metadata citra dan hasil pemilihannya.
- `kode/select_scene.py`, `kode/acquire.py`, `kode/process.py`: pemilihan citra, pengambilan saluran, dan perhitungan NDVI.
- `kode/GEE-Danau-Toba.js`: pemeriksaan silang di Google Earth Engine, dijalankan 22 Desember 2026. Tempel isinya di Code Editor, lalu klik Run.
- `GEE-Hasil.png`: tangkapan layar hasilnya. Angka utama studi kasus tetap berasal dari skrip Python.

Skrip membaca dan menulis berkas di foldernya sendiri. Karena itu, salin isi `kode/` dan `data/` ke satu folder kerja yang baru sebelum menjalankannya. Saluran asli diunduh kembali dari alamat di `selected-scene.json`. Skrip memerlukan GDAL dan NumPy.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:100.000, EPSG:32647. Sumber data pada peta: RBI 1:50.000 (jalan, tepi danau, toponim); batas wilayah BIG edisi Juni 2026; Sentinel-2 L2A 18 Agustus 2025. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
