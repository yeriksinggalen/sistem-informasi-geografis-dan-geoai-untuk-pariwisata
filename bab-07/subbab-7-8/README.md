# 7.8 Studi kasus - perubahan lingkungan kawasan wisata pesisir

Bab 07: Analisis Lingkungan dan Ekstraksi Fitur Spasial

Dua citra Sentinel-2, 17 September 2020 dan 23 September 2025, dibandingkan di sekitar Pulau Lusi pada grid 20 m yang sama. Piksel yang valid pada kedua tanggal mencapai 97,10%.

## Hasil utama

Nilai pada radius 1,5 km dari titik Pulau Lusi:

| Indeks | Median 2020 | Median 2025 | Median selisih per piksel |
| --- | --- | --- | --- |
| NDVI | −0,004 | 0,318 | +0,130 |
| MNDWI | 0,277 | 0,098 | +0,008 |

Batasan: Selisih dua median tidak sama dengan median selisih per piksel. Dua tanggal pengamatan juga tidak cukup untuk membuktikan perubahan permanen.

## Pemeriksaan silang di Google Earth Engine

Perhitungan yang sama dijalankan di Google Earth Engine pada kedua produk citra yang sama. Pada seluruh cakupan hasilnya hampir sama. Pada radius 1,5 km, median berbeda sampai 0,035, tetapi arah perubahannya tetap sama. Earth Engine memakai piksel valid yang lebih sedikit di radius ini (14.738 berbanding 15.055), dan ini kemungkinan ikut menyebabkan selisihnya.

Hasil Python dan Google Earth Engine:

| Ukuran | Python | Earth Engine |
| --- | --- | --- |
| Seluruh cakupan: piksel valid | 266.533 | 265.158 |
| Seluruh cakupan: median selisih NDVI | +0,015 | +0,015 |
| Seluruh cakupan: median selisih MNDWI | +0,058 | +0,058 |
| Radius 1,5 km: median NDVI 2020 | −0,004 | 0,027 |
| Radius 1,5 km: median NDVI 2025 | 0,318 | 0,353 |
| Radius 1,5 km: median selisih NDVI | +0,130 | +0,118 |
| Radius 1,5 km: median MNDWI 2020 | 0,277 | 0,261 |
| Radius 1,5 km: median MNDWI 2025 | 0,098 | 0,068 |
| Radius 1,5 km: median selisih MNDWI | +0,008 | +0,007 |

## Hasil dan visualisasi

- [Peta NDVI dan MNDWI 2020 dan 2025 (PNG)](case-data/Pulau-Lusi-Layout.png)
- [Peta NDVI dan MNDWI 2020 dan 2025 (PDF)](case-data/Pulau-Lusi-Layout.pdf)
- [Ringkasan statistik (CSV)](case-data/hasil/Ringkasan.csv)
- [Ringkasan statistik dan mutu data (JSON)](case-data/data/Ringkasan.json)
- [Hasil di Google Earth Engine (PNG)](case-data/GEE-Hasil.png)

## Data dan metadata

- [Selisih NDVI 2025 dan 2020 (GeoTIFF)](case-data/data/Delta-NDVI.tif)
- [Selisih MNDWI 2025 dan 2020 (GeoTIFF)](case-data/data/Delta-MNDWI.tif)
- [Metadata citra 2020 (JSON)](case-data/data/selected-2020.json)
- [Metadata citra 2025 (JSON)](case-data/data/selected-2025.json)
- [Metode, sumber, dan lisensi](case-data/README.md)

## Kode

- [Pengambilan data (Python)](case-data/kode/acquire.py)
- [Perhitungan indeks dan selisih (Python)](case-data/kode/process.py)
- [Pemeriksaan hasil (Python)](case-data/kode/verify.py). Memerlukan proyek QGIS penulis yang tidak disertakan.
- [Pemeriksaan silang (Google Earth Engine)](case-data/kode/GEE-Pulau-Lusi.js). Dijalankan di Code Editor pada 22 Desember 2026.
- [Tata letak peta A3, PyQGIS 4.4](../../skrip-peta/peta_pulau_lusi.py)

## Referensi ilmiah

- Chan, S. C. Y., Swearer, S. E., & Morris, R. L. (2024). Mangrove cover and extent of protection influence lateral erosion control at hybrid mangrove living shorelines. Estuaries and Coasts, 47, 1517–1530. <https://doi.org/10.1007/s12237-024-01391-2>
- Crameri, N. J., & Ellison, J. C. (2024). Atoll mangrove progradation patterns: Analysis from Jaluit in the Marshall Islands. Estuaries and Coasts, 47, 935–948. <https://doi.org/10.1007/s12237-024-01331-0>
- Hibatullah, M. F., & Mutaqin, B. W. (2024). Marine debris characteristics in various coastal typologies in the Gunungkidul coastal area of Yogyakarta—Indonesia. Discover Geoscience, 2, 28. <https://doi.org/10.1007/s44288-024-00033-1>
- Li, S., Chen, M., Ding, L., Zhang, M., Wei, W., & Luo, B. (2025). Ecosystem assessment of semi-natural tidal flat in the Yangtze estuary by pressure-state-response model and fuzzy comprehensive evaluation method. Anthropocene Coasts, 8, 2. <https://doi.org/10.1007/s44218-024-00068-4>
- Sugiana, I. P., Faiqoh, E., Adame, M. F., Indrawan, G. S., Andiani, A. A. E., Dewi, I. G. A. I. P., & Dharmawan, I. W. E. (2023). Soil greenhouse gas fluxes to the atmosphere during the wet season across mangrove zones in Benoa Bay, Indonesia. Asian Journal of Atmospheric Environment, 17, 13. <https://doi.org/10.1007/s44273-023-00014-9>
- Sunardi, S., Dede, M., Wibowo, S. B., Prasetyo, Y., Astari, A. J., Lukman, L., Lavigne, F., Gomez, C., Nurani, I. W., Sakai, Y., & Kamarudin, M. K. A. (2024). Preliminary assessment of river ecosystem services in the volcanic area of Mount Merapi, Indonesia. Aquatic Ecology, 58, 819–832. <https://doi.org/10.1007/s10452-024-10107-4>
- Tampubolon, L. R. R. U., Marwiyah, S., & Haryati, E. (2025). Integrating CBT and SWOT models for marine ecotourism management in Tlocor Indonesia. Cogent Social Sciences, 11(1), 2494713. <https://doi.org/10.1080/23311886.2025.2494713>
- Vundavilli, H., Mullarney, J. C., & MacDonald, I. T. (2024). The influence of river plume discharge and winds on sediment transport into a coastal mangrove environment. Estuaries and Coasts, 47, 1236–1254. <https://doi.org/10.1007/s12237-024-01367-2>

Teks lengkap artikel tidak disertakan di repositori ini.
