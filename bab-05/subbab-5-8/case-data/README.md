# Studi kasus 5.8: penyaringan awal topografi dan tutupan lahan kawasan Mandalika

Analisis awal memakai ROI persegi panjang 116,27–116,37 BT dan 8,90–8,82 LS di sekitar Kuta–Mandalika, Kabupaten Lombok Tengah, NTB. Ini bukan batas administratif/KEK resmi. Identitas konteks destinasi: https://www.indonesia.travel/id/id/travel-ideas/marine/what-makes-mandalika-an-incredible-destination-these-7-things-will-give-you-the-answer .

## Bahan nyata
- ESA WorldCover 10 m 2021 v200, kelas tutupan lahan berbasis Sentinel-1/2, DOI https://doi.org/10.5281/zenodo.7254221 ; sumber tile https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S09E114_Map.tif ; akses dan lisensi CC BY 4.0 di https://esa-worldcover.org/en/data-access .
- Copernicus GLO-30 Public DSM 30 m, tile S09 E116: https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/Copernicus_DSM_COG_10_S09_00_E116_00_DEM/Copernicus_DSM_COG_10_S09_00_E116_00_DEM.tif ; lisensi https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM .
- © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
- produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
Organisasi penanggung jawab program Copernicus berdasarkan hukum atau pendelegasian tidak bertanggung jawab atas penggunaan Copernicus WorldDEM-30.

## Metode
DEM dan WorldCover diproyeksikan ke EPSG:32750 dan disejajarkan pada grid 30 m; bilinear untuk DSM dan nearest-neighbor untuk kelas land cover. Slope dihitung oleh GDAL dalam derajat. Kelas eksploratif 0–5°, >5–15°, >15° hanya demonstrasi parameter untuk tabulasi silang; bukan pedoman SNI atau keputusan zonasi. Perairan (kelas 80) dan NoData tidak dihitung. Grid 30 m berluas 0,09 ha per sel.

Hasil akumulasi pada 106.370 sel daratan valid (9.573,3 ha) adalah 34,93%, 40,30%, dan 24,77% pada ketiga kelompok kemiringan berturut-turut. Area tersebut **bukan** luas KEK. WorldCover menunjukkan kondisi 2021, bukan penggunaan lahan terkini. DSM memuat permukaan, bukan DTM; diperlukan verifikasi tata ruang, bahaya, status lahan, infrastruktur, ekologi, serta sumber ilmiah untuk menilai kelayakan pengembangan final.

## Berkas dan reproduksi
- `Mandalika-Layout.png` dan `.pdf`: peta hasil.
- `Tabulasi-silang.csv` dan `Ringkasan.json`: luas menurut tutupan lahan dan kelas kemiringan.
- `data/Mandalika-Slope.tif`, `data/Mandalika-SlopeClasses.tif`, `data/Mandalika-LandCover30m.tif`: raster hasil pada grid 30 m, EPSG:32750.
- `kode/process.py`: perhitungan lereng dan tabulasi silang.

Untuk mengulang, salin `kode/process.py` ke folder kerja baru dan unduh tile DSM dari tautan di atas dengan nama `Copernicus_GLO30_S09_E116.tif`. Skrip memerlukan GDAL dan NumPy.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:75.000, EPSG:32750. Sumber data pada peta: RBI 1:25.000 (jalan, sungai, garis pantai, toponim); batas wilayah BIG edisi Juni 2026; ESA WorldCover 2021; Copernicus GLO-30. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
