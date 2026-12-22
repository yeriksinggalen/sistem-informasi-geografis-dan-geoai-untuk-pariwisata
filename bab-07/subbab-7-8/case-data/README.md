# Studi kasus 7.8 – Pulau Lusi, Sidoarjo, Jawa Timur, Indonesia

## Lingkup
Perbandingan observasi dua tanggal terhadap lingkungan pesisir Muara Porong, berdasarkan Sentinel-2A L2A, bukan delineasi Pulau Lusi atau estimasi perubahan tutupan lahan yang tervalidasi. KKP menjelaskan Pulau Lusi sebagai kawasan konservasi mangrove di muara Sungai Porong: https://www.kkp.go.id/news/news-detail/menteri-trenggono-ajak-pemda-dan-masyarakat-jaga-kelestarian-pulau-lusi65c1bd714b862.html. Kemenpar SISParnas mencatat Ekowisata Mangrove Pulau Lusi: https://sisparnas.kemenpar.go.id/p/38724 ; tautan peta resmi listing menunjuk -7.5661922,112.8699226 (listing belum diverifikasi Dinas Pariwisata). Titik hanya referensi lokasi, bukan batas legal atau pusat pasti pulau. Radius 1,5 km adalah jendela analitis yang transparan, mencakup perairan, darat, dan wilayah lain.

## Data dan pengolahan
Dua scene sebenarnya: S2A_49MGM_20200917_2_L2A (17 Sep 2020, pukul 02:50:03 UTC, N05.00, reproses 2023), S2A_49MGM_20250923_0_L2A (23 Sep 2025, pukul 02:50:17 UTC, N05.11). Data Sentinel-2 L2A Copernicus/ESA; katalog publik Element 84 Earth Search https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a. Metadata STAC original lengkap dalam selected-*.json; arsip stac-*.json menyediakan kandidat yang ditelusuri. Geotiff asli dipotong ke cakupan 112,84–112,94 BT / 7,53–7,62 LS pada grid sumber; SCL kandidat 2020 dan 2025 juga disimpan. NIR B08, merah B04, hijau B03, biru B02 (10 m) diagregasi 2×2 menjadi 20 m, B11/SWIR1 dan SCL (20 m) berada pada grid yang sejajar; 1 kolom pinggir tidak lengkap dibuang. Grid final 549×500, 109,8 km².

Skala 0,0001. Pada kedua scene metadata properti earthsearch:boa_offset_applied=true, tetapi aset raster:bands.offset=-0,1 (kontradiksi yang dikenal pada COG legacy; lihat https://github.com/Element84/earth-search/discussions/26). Histogram DN nonzero banyak <1000 pada band perairan dan DN minimum NIR 2020=1; pola ini konsisten dengan offset telah diterapkan dalam COG. Tidak mengurangi 0,1 lagi agar tidak mengubah reflectance air secara artifisial menjadi negatif. Dokumentasi provider: https://github.com/Element84/earth-search/blob/main/docs/collections/sentinel-2-l2a.md. Keputusan ini dan frekuensi DN kecil dicatat dalam hasil/Ringkasan.json. Perbandingan dengan SAFE asli belum dilakukan; anomali radiometri masih merupakan keterbatasan.

SCL retained kelas 4 (vegetasi), 5 (nonvegetasi), 6 (air); seluruh kelas lainnya dan DN nodata 0 dikeluarkan. Mask dibuat per scene, lalu diinterseksi; semua statistik dan peta kedua tanggal memakai piksel identik. NDVI=(B08−B04)/(B08+B04); MNDWI=(B03−B11)/(B03+B11). Selisih = indeks 2025−2020, bukan neraca perubahan fisik. Raw indeks, kelas visual, delta, mask, dan RGB disimpan pada hasil/. RGB dengan stretch dan gamma konsisten; kelas NDVI/MNDWI bersifat deskriptif, bukan hasil klasifikasi tutupan lahan teruji.

Valid bersama 266.533/274.500 (97,0976%) pada keseluruhan cakupan; radius 1,5 km 15.055/17.674 (85,1816%). Median radius NDVI −0,004472 → 0,317758; MNDWI 0,276836 → 0,097804. Median per-piksel delta radius NDVI +0,129896, MNDWI +0,007581 (median selisih berpasangan tidak sama dengan selisih dua median). Statistik rinci hasil/Ringkasan.csv dan json. Angka ini tidak membuktikan peningkatan vegetasi permanen, perubahan garis pantai, sedimentasi permanen, atau penurunan luas air. Pasang surut, sedimen tersuspensi, atmosfer, musim, validitas SCL dan radiometri dapat memengaruhi. Perlu deret waktu, kondisi pasang surut, referensi lapangan dan klasifikasi tervalidasi untuk klaim tersebut.

## Berkas dan reproduksi
- `Pulau-Lusi-Layout.png` dan `.pdf`: peta hasil. Batas Indonesia pada inset berasal dari Natural Earth 1:110 juta (domain publik).
- `hasil/Ringkasan.csv` dan `data/Ringkasan.json`: statistik indeks dan mutu data.
- `data/Delta-NDVI.tif` dan `data/Delta-MNDWI.tif`: selisih 2025 dikurangi 2020, grid 20 m, EPSG:32749, nilai kosong −9999.
- `data/selected-2020.json` dan `data/selected-2025.json`: metadata kedua citra, termasuk alamat setiap saluran.
- `kode/acquire.py`, `kode/process.py`, `kode/verify.py`: pengambilan data, perhitungan, dan pemeriksaan. `verify.py` memerlukan proyek QGIS penulis yang tidak disertakan; skrip itu dilampirkan untuk menunjukkan pemeriksaan yang dilakukan.
- `kode/GEE-Pulau-Lusi.js`: pemeriksaan silang di Google Earth Engine, dijalankan 22 Desember 2026. Tempel isinya di Code Editor, lalu klik Run.
- `GEE-Hasil.png`: tangkapan layar hasilnya. Angka utama studi kasus tetap berasal dari skrip Python.

Skrip membaca dan menulis berkas di foldernya sendiri. Karena itu, salin isi `kode/` dan `data/` ke satu folder kerja yang baru sebelum menjalankannya. `acquire.py` tidak mengunduh saluran inframerah dekat; ambil aset `nir` dari metadata citra yang sama dengan cakupan yang sama. Skrip memerlukan GDAL dan NumPy.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:100.000, EPSG:32749. Sumber data pada peta: RBI 1:25.000 (toponim); Sentinel-2 L2A 17 September 2020 dan 23 September 2025; pin SISParnas. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
