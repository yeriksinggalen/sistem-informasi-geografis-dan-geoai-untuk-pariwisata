# Studi kasus 2.8: model data vektor dan raster di Kota Lama Semarang (analisis awal)

Empat titik destinasi yang benar-benar ada dipilih untuk membandingkan geometri diskret vektor dengan raster sel berukuran 30 m pada luasan spasial yang sama. Titik adalah koordinat indikatif sumber publik; bukan pengukuran GNSS lapangan, batas bangunan, koordinat pintu masuk, atau sensus seluruh daya tarik Kota Lama. Peta tidak mengklasifikasikan zona bencana atau membuktikan ketinggian bangunan.

## Sumber
- Gereja Blenduk, koordinat Wikidata Q4350177 tanpa rujukan survei, identitas dan alamat dikonfirmasi situs cagar budaya Pemkot: https://www.wikidata.org/wiki/Q4350177 ; https://cagarbudaya.semarangkota.go.id/page/halaman/122 .
- Gedung Marba, koordinat Wikidata Q106281685, identitas situs cagar budaya Pemkot: https://www.wikidata.org/wiki/Q106281685 ; https://cagarbudaya.semarangkota.go.id/page/halaman/119 .
- Stasiun Tawang, Wikidata Q2836773 mencatat koordinat dengan rujukan SINAR BIG, identitas tercatat pada kajian Disbudpar: https://www.wikidata.org/wiki/Q2836773 ; https://pariwisata.semarangkota.go.id/frontend/web/download/kajian_mice_kota_semarang.pdf . Portal BIG tidak diperiksa langsung untuk titik ini.
- Museum Kota Lama, koordinat dalam tabel penelitian Undip: https://eprints2.undip.ac.id/id/eprint/40892/6/%28BAB%204%29Muhamad%20Alvis%20Akira_40030722066020_%20D3%20Perencanaan%20Tata%20Ruang%20Wilayah%20Dan%20Kota%20K.pdf#page=5 ; identitas dikonfirmasi laporan RRI: https://rri.co.id/semarang/berita-lain/2729966/museum-kota-lama-semarang-destinasi-wisata-edukasi . Tidak ada foto atau tabel sumber yang disalin sebagai gambar.
- Copernicus DEM GLO-30 Public, tile S07 E110 dari AWS mirror: https://registry.opendata.aws/copernicus-dem/ ; sumber https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/Copernicus_DSM_COG_10_S07_00_E110_00_DEM/Copernicus_DSM_COG_10_S07_00_E110_00_DEM.tif . Lisensi/atribusi https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM . Raster diproyeksikan EPSG:32749, bilinear, 30 m.


produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

Organisasi penanggung jawab program Copernicus berdasarkan hukum atau pendelegasian tidak bertanggung jawab atas penggunaan Copernicus WorldDEM-30.

## Berkas dan reproduksi
- `Kota-Lama-Layout.png` dan `.pdf`: peta hasil.
- `DSM-summary.csv`: statistik seluruh potongan raster, bukan hanya di titik destinasi.
- `data/Titik-destinasi.csv`: empat titik beserta sumber dan status koordinatnya.
- `kode/build_case.py`: menyiapkan data dan menyusun peta.

Untuk mengulang, salin `kode/build_case.py` ke folder kerja baru, lalu unduh tile Copernicus DEM dari tautan di atas dengan nama `Copernicus_GLO30_S07_E110.tif`. Jalankan skrip dengan Python bawaan QGIS 3.40 atau yang lebih baru.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:10.000, EPSG:32749. Sumber data pada peta: OpenStreetMap (jalan, rel, perairan, bangunan); batas wilayah BIG edisi Juni 2026; Copernicus GLO-30; titik Wikidata dan Undip. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
