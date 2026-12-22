# 9.8 Studi kasus - deteksi bangunan di sekitar kawasan Malioboro

Bab 09: Deep Learning dan Computer Vision Geospasial

Tapak bangunan dari Microsoft Global ML Building Footprints diseleksi pada jendela seluas 6,10 km² di sekitar Malioboro, Yogyakarta, lalu dikelompokkan menurut luas.

## Hasil utama

Bangunan menurut luas tapak:

| Kelas luas | Jumlah |
| --- | --- |
| Kurang dari 50 m² | 849 |
| 50–200 m² | 2.065 |
| Lebih dari 200 m² | 2.245 |
| Seluruhnya | 5.159 |

Batasan: Data sumber tidak memuat tingkat keyakinan deteksi dan tinggi bangunan. Bentuk tapak tidak menunjukkan fungsi bangunan; penanda wisata berasal dari sumber lain.

## Hasil dan visualisasi

- [Peta bangunan terdeteksi (PNG)](case-data/Layout.png)
- [Peta bangunan terdeteksi (PDF)](case-data/Layout.pdf)
- [Jumlah bangunan per kelas luas (CSV)](case-data/Summary.csv)
- [Ringkasan (JSON)](case-data/data/Summary.json)

## Data dan metadata

- [5.159 tapak bangunan (GeoJSON, 2,8 MB)](case-data/data/Building-Footprints.geojson)
- [Jendela analisis (GeoJSON)](case-data/data/ROI.geojson)
- [Penanda wisata (GeoJSON)](case-data/data/Penanda-Wisata.geojson)
- [Metadata data sumber (JSON)](case-data/data/tile-metadata.json)
- [Metode, sumber, dan lisensi](case-data/README.md)

## Kode

- [Seleksi dan perhitungan luas (Python)](case-data/kode/process.py)
- [Tata letak peta A3, PyQGIS 4.4](../../skrip-peta/peta_malioboro.py)

## Referensi ilmiah

- Chen, X., & Biljecki, F. (2022). Mining real estate ads and property transactions for building and amenity data acquisition. Urban Informatics, 1, 12. <https://doi.org/10.1007/s44212-022-00012-2>
- Darin, E., Dicko, A. H., Galal, H., Moreno Jimenez, R., Park, H., Tatem, A. J., & Qader, S. (2024). Mapping refugee populations at high resolution by unlocking humanitarian administrative data. Journal of International Humanitarian Action, 9, 14. <https://doi.org/10.1186/s41018-024-00157-6>
- Hamde, N. S., Kumar, A., & Maithani, S. (2021). Fuzzy machine learning approach for transitioned building footprints extraction using dual-sensor temporal data. SN Applied Sciences, 3, 414. <https://doi.org/10.1007/s42452-021-04403-z>
- Memduhoğlu, A., Fulman, N., & Zipf, A. (2024). Enriching building function classification using Large Language Model embeddings of OpenStreetMap Tags. Earth Science Informatics, 17, 5403–5418. <https://doi.org/10.1007/s12145-024-01463-8>
- Pradana, M. R., Dimyati, M., & Gamal, A. (2025). Harmonizing street-view semantics and spatial predictors for dominant urban visual composition modelling. Computational Urban Science, 5, 50. <https://doi.org/10.1007/s43762-025-00210-z>
- Royer, P. D., Du, W., & Schneider, K. (2022). Rapid evaluation and response to impacts on critical end-use loads following natural hazard-driven power outages: A modular and responsive geospatial technology. International Journal of Disaster Risk Science, 13, 415–434. <https://doi.org/10.1007/s13753-022-00413-6>
- Tasyurek, M. (2025). BBD: A new hybrid method for geospatial building boundary detection from huge size satellite imagery. Multimedia Tools and Applications, 84, 8515–8545. <https://doi.org/10.1007/s11042-024-19279-5>
- Xia, H., Wu, J., Yao, J., Zhu, H., Gong, A., Yang, J., Hu, L., & Mo, F. (2023). A deep learning application for building damage assessment using ultra-high-resolution remote sensing imagery in Turkey earthquake. International Journal of Disaster Risk Science, 14, 947–962. <https://doi.org/10.1007/s13753-023-00526-6>

Teks lengkap artikel tidak disertakan di repositori ini.
