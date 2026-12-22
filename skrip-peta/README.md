# Skrip tata letak peta

Skrip pembuat peta A3 studi kasus dengan QGIS 4.4.0 (PyQGIS). Tata letak mengacu pada SNI 19-6727-2002, disesuaikan untuk peta tematik; bukan pernyataan kesesuaian atau sertifikasi SNI. Skrip hanya mengatur penyajian. Data analisis dan angka hasil tidak diubah, dan angka pada peta diperiksa terhadap CSV/JSON studi kasus saat peta dibuat.

## Peta

Semua data dasar diakses 22 Desember 2026. Diagram lokasi memakai batas kabupaten/kota BIG yang digeneralisasi dan Natural Earth.

| Peta | Skrip | Berkas hasil | Skala | EPSG | Sumber data |
|---|---|---|---|---|---|
| 1.8 | `peta_borobudur.py` | `Borobudur-Layout` | 1:20.000 | 32749 | RBI 1:25.000 (jalan, sungai, permukiman, toponim); batas wilayah BIG edisi Juni 2026; Copernicus GLO-30; UNESCO 592 |
| 2.8 | `peta_kota_lama.py` | `Kota-Lama-Layout` | 1:10.000 | 32749 | OpenStreetMap (jalan, rel, perairan, bangunan); batas wilayah BIG edisi Juni 2026; Copernicus GLO-30; titik Wikidata dan Undip |
| 3.8 | `peta_dtw_ciamis.py` | `Layout` | 1:400.000 | 32749 | RBI 1:25.000 (jalan, rel, sungai, garis pantai, toponim, disaring); batas wilayah BIG edisi Juni 2026; titik SISParnas diakses 19 Desember 2026 |
| 4.8 | `peta_danau_toba.py` | `Danau-Toba-Layout` | 1:100.000 | 32647 | RBI 1:50.000 (jalan, tepi danau, toponim); batas wilayah BIG edisi Juni 2026; Sentinel-2 L2A 18 Agustus 2025 |
| 5.8 | `peta_mandalika.py` | `Mandalika-Layout` | 1:75.000 | 32750 | RBI 1:25.000 (jalan, sungai, garis pantai, toponim); batas wilayah BIG edisi Juni 2026; ESA WorldCover 2021; Copernicus GLO-30 |
| 6.8 | `peta_denpasar.py` | `Denpasar-Layout` | 1:100.000 | 32750 | RBI 1:25.000 (jalan, sungai, garis pantai, toponim); nama wilayah BIG edisi Juni 2026; titik DTW dan batas RTRW Satu Data Denpasar |
| 7.8 | `peta_pulau_lusi.py` | `Pulau-Lusi-Layout` | 1:100.000 | 32749 | RBI 1:25.000 (toponim); Sentinel-2 L2A 17 September 2020 dan 23 September 2025; pin SISParnas |
| 8.8 | `peta_bromo.py` | `Bromo-Layout` | 1:150.000 | 32749 | RBI 1:25.000 (jalan, toponim); batas wilayah BIG edisi Juni 2026; Sentinel-2 L2A 14 Juli 2021; ESA WorldCover 2021 |
| 9.8 | `peta_malioboro.py` | `Layout` | 1:12.500 dan 1:5.000 | 32749 | OpenStreetMap (jalan, rel, sungai); batas wilayah BIG edisi Juni 2026; Microsoft Global ML Building Footprints; UNESCO 1671; Wikidata |
| 10.8 | `peta_labuan_bajo.py` | `Labuan-Bajo-NDVI, Labuan-Bajo-RGB` | 1:90.000 | 32750 | RBI 1:25.000 (garis pantai, toponim); OpenStreetMap (jalan utama, landasan); Sentinel-2 L2A 27 Agustus 2020 dan 5 September 2025 |
| 11.8 | `peta_rute.py` | `Layout` | 1:4.000 | 32748 dan 32749 | OpenStreetMap (jalan, rel, perairan, bangunan, penanda); batas wilayah BIG edisi Juni 2026; rute Valhalla (FOSSGIS) |
| 12.8 | `peta_komodo.py` | `Komodo-Layout` | 1:250.000 | 32750 | RBI 1:25.000 (garis pantai, toponim); ESA WorldCover 2021 |
| 13.8 | `peta_banjir_ciamis.py` | `Layout` | 1:400.000 | 32749 | RBI 1:25.000 (jalan, rel, sungai, garis pantai, toponim, disaring); batas wilayah BIG edisi Juni 2026; titik SISParnas; JRC/CEMS GloFAS v2.1.2 RP100 |

## Berkas pendukung

| Berkas | Fungsi |
|---|---|
| `sni_layout.py` | Modul bersama: bingkai, kolom informasi tepi, grid, simbol, legenda, diagram lokasi, ekspor |
| `ciamis_dasar.py` | Data titik dan peta dasar bersama untuk peta 3.8 dan 13.8 |
| `unduh_rbi.py` | Mengunduh data dasar satu studi kasus dari layanan BIG (1:25.000, `--skala 50`, atau `--skala reg` untuk dua kabupaten) |
| `unduh_inset.py` | Mengunduh batas kabupaten/kota untuk diagram lokasi |
| `osm_ke_gpkg.py` | Mengubah hasil Overpass API menjadi GeoPackage peta dasar |

## Sumber data dasar

- Rupabumi Indonesia (RBI), Badan Informasi Geospasial (BIG): https://geoservices.big.go.id/rbi/rest/services/BASEMAP/Rupabumi_Indonesia/MapServer
- Batas wilayah administrasi, BIG, edisi Juni 2026: https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH (batas desa sebagian indikatif; bukan rujukan resmi batas)
- OpenStreetMap: © kontributor OpenStreetMap, ODbL 1.0, https://www.openstreetmap.org/copyright. Dipakai bila RBI tidak memuat bangunan atau nama jalan. Kelas jalan OSM disetarakan dengan kelas penyajian peta dasar.
- Negara lain pada diagram lokasi: Natural Earth, skala 1:110 juta (domain publik)

Data BIG tidak disertakan di repositori ini karena ketentuan redistribusinya belum dipastikan. Unduh langsung dari layanan BIG dengan `unduh_rbi.py` dan `unduh_inset.py`. Data OSM juga tidak disertakan; unduh melalui Overpass API lalu ubah dengan `osm_ke_gpkg.py`.

## Menjalankan

Skrip mengikuti susunan folder kerja penulis: skrip di `QGIS/_sni/`, data di `QGIS/BAB xx/Subbab x.8/`, dan hasil ekspor di `Layout/BAB xx/Subbab x.8/`. Jalankan dengan Python bawaan QGIS; argumen pertama yang opsional adalah folder keluaran lain.
