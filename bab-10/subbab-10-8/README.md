# 10.8 Studi kasus - dinamika kawasan pariwisata Labuan Bajo

Bab 10: Analisis Spasiotemporal dan Pemodelan Prediktif

Citra Sentinel-2 27 Agustus 2020 dan 5 September 2025 dibandingkan di Labuan Bajo pada 365.220 piksel daratan yang valid pada kedua tanggal. Median perubahan NDVI per piksel adalah +0,0513.

## Hasil utama

Kelas perubahan NDVI dengan ambang ±0,10:

| Kelas | Jumlah piksel | Bagian |
| --- | --- | --- |
| Menurun | 38.021 | 10,41% |
| Di dalam ambang | 203.479 | 55,71% |
| Meningkat | 123.720 | 33,88% |

Batasan: Ambang bersifat eksploratif. Dua tanggal pengamatan tidak membuktikan perubahan permanen dan tidak menjelaskan penyebabnya.

## Pemeriksaan silang di Google Earth Engine

Perhitungan yang sama dijalankan di Google Earth Engine pada kedua produk citra yang sama. Bagian setiap kelas perubahan berbeda kurang dari 0,1 poin persentase.

Hasil Python dan Google Earth Engine:

| Ukuran | Python | Earth Engine |
| --- | --- | --- |
| Piksel daratan bersama | 365.220 | 366.460 |
| Median NDVI 2020 | 0,434 | 0,435 |
| Median NDVI 2025 | 0,516 | 0,516 |
| Median selisih NDVI | +0,0513 | +0,0511 |
| Menurun | 10,41% | 10,44% |
| Di dalam ambang | 55,71% | 55,73% |
| Meningkat | 33,88% | 33,83% |

## Hasil dan visualisasi

- [Peta perubahan NDVI (PNG)](case-data/Labuan-Bajo-NDVI.png)
- [Peta perubahan NDVI (PDF)](case-data/Labuan-Bajo-NDVI.pdf)
- [Peta komposit warna alami (PNG)](case-data/Labuan-Bajo-RGB.png)
- [Ringkasan statistik (CSV)](case-data/Ringkasan.csv)
- [Ringkasan statistik (JSON)](case-data/data/Ringkasan.json)
- [Hasil di Google Earth Engine (PNG)](case-data/GEE-Hasil.png)

## Data dan metadata

- [Selisih NDVI 2025 dan 2020 (GeoTIFF)](case-data/data/NDVI-difference.tif)
- [Kelas perubahan NDVI (GeoTIFF)](case-data/data/NDVI-change-class.tif)
- [Metadata citra 2020 (JSON)](case-data/data/selected-2020.json)
- [Metadata citra 2025 (JSON)](case-data/data/selected-2025.json)
- [Metode, sumber, dan lisensi](case-data/README.md)

## Kode

- [Pencarian citra (Python)](case-data/kode/stac_search.py)
- [Pengambilan data (Python)](case-data/kode/acquire.py)
- [Perhitungan perubahan (Python)](case-data/kode/process.py)
- [Pemeriksaan hasil (Python)](case-data/kode/verify.py). Memerlukan proyek QGIS penulis yang tidak disertakan.
- [Pemeriksaan silang (Google Earth Engine)](case-data/kode/GEE-Labuan-Bajo.js). Dijalankan di Code Editor pada 22 Desember 2026.
- [Tata letak peta A3, PyQGIS 4.4](../../skrip-peta/peta_labuan_bajo.py)

## Referensi ilmiah

- Barros, J. L., Tavares, A. O., & Santos, P. P. (2021). Land use and land cover dynamics in Leiria City: Relation between peri-urbanization processes and hydro-geomorphologic disasters. Natural Hazards, 106, 757–784. <https://doi.org/10.1007/s11069-020-04490-y>
- Burroughs, C., & Rodríguez-Troncoso, A. P. (2024). Contrasts in ecological assessment and tourism sector perceptions of coral reefs: A case study at Islas Marietas National Park. Discover Oceans, 1, 10. <https://doi.org/10.1007/s44289-024-00014-9>
- Leeuwerik, R. N. C. (2025). Tracing prescribed knowledge flows in wastewater management policies: An AI-assisted, governmentality-informed framework with insights from Indonesia. Environmental Management, 75, 3461–3478. <https://doi.org/10.1007/s00267-025-02277-0>
- Lewis, J. P., Giery, S. T., Rossin, K. A., Rossin, K. A., Cissell, J. R., Steinberg, M. K., Sanchez, N. L., Adams, A. J., & Layman, C. A. (2025). Community-based mangrove restoration following a catastrophic hurricane in The Bahamas. Wetlands Ecology and Management, 33, 46. <https://doi.org/10.1007/s11273-025-10053-4>
- Mncwabe, N. P., Mutanga, O., Matongera, T. N., & Odindi, J. (2025). Monitoring bush encroachment in Bisley Nature Reserve using RapidEye and PlanetScope data. Landscape Ecology, 40, 138. <https://doi.org/10.1007/s10980-025-02151-8>
- N. A., A., Makhdumi, W., G. S., D., & B., J. P. (2025). Coastal vulnerability assessment of the Kasaragod Coast in Kerala, West Coast of India. Anthropocene Coasts, 8, 38. <https://doi.org/10.1007/s44218-025-00096-8>
- Partelow, S. (2021). Social capital and community disaster resilience: Post-earthquake tourism recovery on Gili Trawangan, Indonesia. Sustainability Science, 16, 203–220. <https://doi.org/10.1007/s11625-020-00854-2>
- Rahayu, Y. P., Kusumaningtyas, M. A., Daulat, A., Rustam, A., Suryono, D. D., Salim, H. L., Ati, R. N. A., Sudirman, N., Kepel, T. L., Hutahaean, A. A., & Adi, N. S. (2023). Sedimentary seagrass carbon stock and sources of organic carbon across contrasting seagrass meadows in Indonesia. Environmental Science and Pollution Research, 30, 97754–97764. <https://doi.org/10.1007/s11356-023-29257-3>

Teks lengkap artikel tidak disertakan di repositori ini.
