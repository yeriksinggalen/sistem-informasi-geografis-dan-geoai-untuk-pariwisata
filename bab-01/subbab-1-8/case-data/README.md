# Studi kasus 1.8: Pemetaan komponen Situs Warisan Dunia Borobudur (analisis awal)

Peta ini menunjukkan lokasi tiga komponen listed pada UNESCO World Heritage Centre. Koordinat DMS ditranskripsikan dari tabel geografis World Heritage property 592, lalu dikonversi ke desimal WGS 84. QGIS menghitung jarak geodesik antartitik pada elipsoid WGS84, bukan jarak jalan atau waktu perjalanan. Data tiga titik bukan inventaris seluruh daya tarik wisata kawasan.

## Hasil perhitungan dari data resmi
- Borobudur–Mendut: 2,914503 km
- Borobudur–Pawon: 1,748035 km
- Mendut–Pawon: 1,166495 km

## Sumber dan metadata
- UNESCO World Heritage Centre, Borobudur Temple Compounds, daftar komponen geografis: https://whc.unesco.org/en/list/592/maps/ (diakses 22 Desember 2026). Hanya fakta koordinat dan luas yang dicatat kembali dalam CSV; peta asli UNESCO tidak disalin.
- Natural Earth 1:110m Admin 0 countries, public domain: https://www.naturalearthdata.com/downloads/110m-cultural-vectors/ ; lisensi https://www.naturalearthdata.com/about/terms-of-use/. Indonesia difilter untuk inset.
- Copernicus DEM GLO-30 Public, tile S08 E110 (AWS mirror 2021 release): https://registry.opendata.aws/copernicus-dem/ ; sumber tile https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/Copernicus_DSM_COG_10_S08_00_E110_00_DEM/Copernicus_DSM_COG_10_S08_00_E110_00_DEM.tif . Lisensi dan atribusi: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM. DSM diproyeksikan ke EPSG:32749, resampling bilinear 30m, dipotong di sekitar tiga komponen; hillshade azimut 315°, altitude 45°. DSM memuat permukaan termasuk bangunan/vegetasi, bukan DTM atau pengukuran lapangan.

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

Organisasi penanggung jawab program Copernicus berdasarkan hukum atau pendelegasian tidak bertanggung jawab atas penggunaan Copernicus WorldDEM-30.

## Berkas dan reproduksi
- `Borobudur-Layout.png` dan `.pdf`: peta hasil.
- `Jarak-geodesik.csv`: jarak antarkomponen.
- `data/UNESCO-points.csv`: koordinat dan luas tiga komponen dari UNESCO.
- `kode/build_case.py`: menghitung jarak dan menyusun peta.

Untuk mengulang, salin `kode/build_case.py` ke folder kerja baru. Letakkan ZIP Natural Earth yang sudah diekstrak di folder `natural-earth`, dan tile Copernicus DEM dengan nama `Copernicus_GLO30_S08_E110.tif`. Keduanya diunduh dari tautan sumber di atas. Jalankan skrip dengan Python bawaan QGIS 3.40 atau yang lebih baru.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:20.000, EPSG:32749. Sumber data pada peta: RBI 1:25.000 (jalan, sungai, permukiman, toponim); batas wilayah BIG edisi Juni 2026; Copernicus GLO-30; UNESCO 592. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
