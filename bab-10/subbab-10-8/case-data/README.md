# Studi kasus 10.8: Labuan Bajo, Manggarai Barat, Indonesia

## Data dan konteks
Labuan Bajo merupakan gerbang menuju Taman Nasional Komodo dan destinasi prioritas Indonesia (Kementerian Pariwisata, Indonesia Travel: https://www.indonesia.travel/id/id/destination/bali-nusa-tenggara/east-nusa-tenggara/labuan-bajo). Area observasi berupa persegi panjang analitis 119.84°E–119.92°E, 8.53°S–8.44°S, bukan batas administratif. Pusat area pada inset tidak diartikan sebagai titik resmi destinasi atau terminal.
Data asli: Copernicus Sentinel-2 Level-2A melalui Earth Search STAC (https://earth-search.aws.element84.com/v1). Contains modified Copernicus Sentinel data [2020, 2025]. Dokumentasi produk: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/S2L2A.html. Raster yang disertakan adalah potongan area pengamatan, bukan seluruh tile.
Inset: Natural Earth 1:110m Admin 0 Countries, public domain (https://www.naturalearthdata.com/about/terms-of-use/); Indonesia disalin ke Locator.gpkg.

## Metode reproduksibel dan QC
1. Metadata STAC mencakup pencarian 15 Agustus–30 September, 2020 dan 2025. Dari 34 (2020) dan 27 (2025) objek, pilih enam kandidat tiap periode dengan cloud cover tile terendah. Ranking lokal dihitung dari SCL kelas 4/5/6; pasangan tertinggi ialah S2B_50LRR_20200827_1_L2A (98,49%) dan S2C_50LRR_20250905_0_L2A (95,63%). Kandidat, metadata penuh, serta identitas scene terpilih disimpan dalam JSON.
2. Red B4 dan NIR B8 dipotong dengan grid UTM 50S, 10 m; B2/B3 dipakai untuk komposit RGB visual dengan peregangan konsisten. SCL 20 m diselaraskan dengan nearest-neighbour. Nilai reflektansi mengikuti scale dan metadata offset Earth Search; kedua scene menyatakan BOA offset sudah diterapkan sehingga tidak diterapkan dua kali.
3. NDVI=(NIR−red)/(NIR+red). Piksel no data, reflektansi negatif, denominator tak positif dan kelas selain 4/5/6 dibuang. Setelah pengecekan nilai spektral valid: 98,29% area 2020 dan 95,44% area 2025. Perbandingan dibatasi pada piksel darat yang valid pada kedua tanggal (SCL 4/5); air termasuk dalam ROI tetapi tidak dianalisis NDVI.
4. Statistik pasangan 365.220 piksel (41,66% keseluruhan ROI dan 91,23% gabungan piksel darat valid). Median NDVI 2020 0,4341, median NDVI 2025 0,5161; **median selisih per piksel**, bukan selisih dua median, +0,05134. Kategori eksploratif ΔNDVI <−0,10 = 10,41%, −0,10 sampai +0,10 = 55,71%, >+0,10 = 33,88%. Ambang adalah aturan analitis, bukan kelas ekologi baku. RGB mempertahankan awan yang terlihat sebagai konteks visual; NDVI pasangan dan peta selisih sudah dimask.
5. Dua tanggal di musim yang kurang lebih sama mengurangi, tetapi tidak menghilangkan, variasi musiman. Perbedaan sensor, kelembapan, kondisi atmosfir, geometri pandang, aktivitas vegetasi harian, dan mask dapat memengaruhi hasil. Dua potret tidak membuktikan perubahan permanen, tren, deforestasi, pembangunan hotel, pertumbuhan jumlah wisatawan, atau dampak kausal pariwisata. Validasi temporal tambahan dan data lapangan diperlukan sebelum membuat keputusan.

## Berkas dan reproduksi
- `Labuan-Bajo-NDVI.png` dan `.pdf`, `Labuan-Bajo-RGB.png`: peta hasil.
- `Ringkasan.csv` dan `data/Ringkasan.json`: mutu data dan hasil indikator.
- `data/NDVI-difference.tif`: selisih NDVI 2025 dikurangi 2020, 10 m, EPSG:32750, nilai kosong −9999.
- `data/NDVI-change-class.tif`: kelas 1 menurun, 2 di dalam ambang, 3 meningkat, dan 0 tanpa data.
- `data/selected-2020.json` dan `data/selected-2025.json`: metadata kedua citra.
- `kode/`: `stac_search.py`, `acquire.py`, lalu `process.py`, dijalankan menurut urutan ini. `verify.py` memerlukan proyek QGIS penulis yang tidak disertakan; skrip itu dilampirkan untuk menunjukkan pemeriksaan yang dilakukan.
- `kode/GEE-Labuan-Bajo.js`: pemeriksaan silang di Google Earth Engine, dijalankan 22 Desember 2026. Tempel isinya di Code Editor, lalu klik Run.
- `GEE-Hasil.png`: tangkapan layar hasilnya. Angka utama studi kasus tetap berasal dari skrip Python.

Skrip membaca dan menulis berkas di foldernya sendiri. Karena itu, salin isi `kode/` dan `data/` ke satu folder kerja yang baru sebelum menjalankannya. Tahap pengambilan data memerlukan internet. Skrip memerlukan GDAL dan NumPy.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:90.000, EPSG:32750. Sumber data pada peta: RBI 1:25.000 (garis pantai, toponim); OpenStreetMap (jalan utama, landasan); Sentinel-2 L2A 27 Agustus 2020 dan 5 September 2025. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
