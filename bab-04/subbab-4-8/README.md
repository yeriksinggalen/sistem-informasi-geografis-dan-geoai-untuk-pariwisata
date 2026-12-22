# 4.8 Studi kasus - pengamatan lingkungan destinasi Danau Toba

Bab 04: Penginderaan Jauh dan Pengolahan Citra Satelit

Satu citra Sentinel-2 tanggal 18 Agustus 2025 di sekitar Parapat, Danau Toba, diolah menjadi indeks vegetasi NDVI pada resolusi 10 m.

## Hasil utama

Ringkasan NDVI:

| Ukuran | Nilai |
| --- | --- |
| Piksel valid | 1.750.962 dari 1.757.120 (99,65%) |
| Median NDVI daratan | 0,773 |
| Median NDVI perairan | −0,016 |
| Tutupan awan seluruh citra | 8,75% |

Batasan: Hasil berasal dari satu tanggal pengamatan, sehingga tidak menunjukkan tren dan belum diperiksa di lapangan.

## Pemeriksaan silang di Google Earth Engine

Perhitungan yang sama dijalankan di Google Earth Engine pada produk citra dan grid yang sama. Kedua hasil hampir sama; jumlah piksel valid berbeda 0,14%.

Hasil Python dan Google Earth Engine:

| Ukuran | Python | Earth Engine |
| --- | --- | --- |
| Piksel seluruhnya | 1.757.120 | 1.757.120 |
| Piksel valid | 1.750.962 | 1.753.391 |
| Median NDVI daratan | 0,7725 | 0,7725 |
| Median NDVI perairan | −0,0162 | −0,0161 |

## Hasil dan visualisasi

- [Peta citra dan NDVI (PNG)](case-data/Danau-Toba-Layout.png)
- [Peta citra dan NDVI (PDF)](case-data/Danau-Toba-Layout.pdf)
- [Ringkasan NDVI (CSV)](case-data/NDVI-summary.csv)
- [Ringkasan NDVI (JSON)](case-data/data/NDVI-summary.json)
- [Hasil di Google Earth Engine (PNG)](case-data/GEE-Hasil.png)

## Data dan metadata

- [NDVI 10 m (GeoTIFF, 5,7 MB)](case-data/data/NDVI.tif)
- [Metadata citra terpilih (JSON)](case-data/data/selected-scene.json)
- [Hasil pemilihan citra (JSON)](case-data/data/scene-selection.json)
- [Metode, sumber, dan lisensi](case-data/README.md)

## Kode

- [Pemilihan citra (Python)](case-data/kode/select_scene.py)
- [Pengambilan data (Python)](case-data/kode/acquire.py)
- [Perhitungan NDVI (Python)](case-data/kode/process.py)
- [Pemeriksaan silang (Google Earth Engine)](case-data/kode/GEE-Danau-Toba.js). Dijalankan di Code Editor pada 22 Desember 2026.
- [Tata letak peta A3, PyQGIS 4.4](../../skrip-peta/peta_danau_toba.py)

## Referensi ilmiah

- Divyanjali, Thakur, G., Priyanka, Singh, R., Gehlot, A., Twala, B., Priyadarshi, N., & Akram, S. V. (2023). Assessment of environmental degradation of lakes of Nainital district: An ecohydrological perspective. SN Applied Sciences, 5, Article 271. <https://doi.org/10.1007/s42452-023-05491-9>
- Kleinschroth, F., Winton, R. S., Calamita, E., Niggemann, F., Botter, M., Wehrli, B., & Ghazoul, J. (2021). Living with floating vegetation invasions. Ambio, 50, 125–137. <https://doi.org/10.1007/s13280-020-01360-6>
- Lumban Toruan, R., Lukman, L., Coggins, L. X., & Ghadouani, A. (2023). Zooplankton size-structure dynamics of a lowland tropical floodplain lake. Aquatic Sciences, 85, Article 92. <https://doi.org/10.1007/s00027-023-00982-8>
- Mohsen, A., Fleit, G., Kiss, T., & Baranya, S. (2025). Decoding spatiotemporal dynamics of suspended sediment and vegetation in shallow reservoirs with Sentinel-2 and ANNs: A case study of Lake Tisza, Hungary. Environmental Monitoring and Assessment, 197, Article 1249. <https://doi.org/10.1007/s10661-025-14662-7>
- Muhe, S., & Argaw, M. (2022). Estimation of above-ground biomass in tropical afro-montane forest using Sentinel-2 derived indices. Environmental Systems Research, 11, Article 5. <https://doi.org/10.1186/s40068-022-00250-y>
- Nomosatryo, S., Tjallingii, R., Henny, C., Ridwansyah, I., Wagner, D., Tomás, S., & Kallmeyer, J. (2023). Surface sediment composition and depositional environments in tropical Lake Sentani, Papua Province, Indonesia. Journal of Paleolimnology, 69, 1–20. <https://doi.org/10.1007/s10933-022-00259-4>
- Selmeczy, G. B., Tapolczai, K., & Padisák, J. (2023). Catchment land use drivers are weak predictors of lakes’ phytoplankton assemblage structure at functional group level. Hydrobiologia, 850, 2075–2088. <https://doi.org/10.1007/s10750-023-05219-1>
- Tesfaye, A. A., & Awoke, B. G. (2021). Evaluation of the saturation property of vegetation indices derived from Sentinel-2 in mixed crop-forest ecosystem. Spatial Information Research, 29, 109–121. <https://doi.org/10.1007/s41324-020-00339-5>

Teks lengkap artikel tidak disertakan di repositori ini.
