# 8.8 Studi kasus - klasifikasi tutupan lahan destinasi

Bab 08: Machine Learning untuk Analisis Geospasial

Random Forest mengelompokkan lima kelas tutupan lahan di Bromo–Tengger dari citra Sentinel-2 14 Juli 2021. Label rujukan diambil dari ESA WorldCover 2021, dan pengujian memakai blok yang terpisah secara spasial.

## Hasil utama

Kesesuaian pada 118.788 piksel uji:

| Kelas | Presisi | Recall | F1 |
| --- | --- | --- | --- |
| Pohon | 0,930 | 0,696 | 0,796 |
| Semak atau rumput | 0,749 | 0,676 | 0,711 |
| Tanaman budidaya | 0,102 | 0,668 | 0,178 |
| Terbangun | 0,286 | 0,780 | 0,419 |
| Lahan terbuka | 0,835 | 0,908 | 0,870 |

Batasan: Kesesuaian keseluruhan 69,91%, F1 makro 0,595, dan kappa 0,508. Selalu menebak kelas terbanyak sudah memberi 64,91%. Label rujukan juga hasil model, sehingga angka ini mengukur kesesuaian dengan WorldCover, bukan akurasi di lapangan.

## Hasil dan visualisasi

- [Peta klasifikasi (PNG)](case-data/Bromo-Layout.png)
- [Peta klasifikasi (PDF)](case-data/Bromo-Layout.pdf)
- [Matriks kesesuaian (CSV)](case-data/hasil/Confusion-matrix.csv)
- [Ukuran per kelas (CSV)](case-data/hasil/Per-class.csv)
- [Ringkasan evaluasi (JSON)](case-data/data/Agreement.json)

## Data dan metadata

- [Hasil klasifikasi Random Forest (GeoTIFF)](case-data/data/Prediksi-RF.tif)
- [Label rujukan lima kelas (GeoTIFF)](case-data/data/Referensi-kelompok.tif)
- [Pembagian blok latih dan uji (GeoTIFF)](case-data/data/Pembagian-spasial.tif)
- [Metadata citra terpilih (JSON)](case-data/data/selected.json)
- [Catatan penyiapan data (JSON)](case-data/data/Preparation.json)
- [Metode, sumber, dan lisensi](case-data/README.md)

## Kode

- [Pengambilan data (Python)](case-data/kode/acquire.py)
- [Penyiapan fitur dan blok (Python)](case-data/kode/prepare.py)
- [Pelatihan dan evaluasi (Python)](case-data/kode/train.py)
- [Penulisan raster hasil (Python)](case-data/kode/write.py)
- [Pemeriksaan hasil (Python)](case-data/kode/verify.py). Memerlukan proyek QGIS penulis yang tidak disertakan.
- [Tata letak peta A3, PyQGIS 4.4](../../skrip-peta/peta_bromo.py)

## Referensi ilmiah

- Adebangbe, S. A., Dixon, D. P., & Barrett, B. (2025). Evaluating contaminated land and the environmental impact of oil spills in the Niger Delta region: A remote sensing-based approach. Environmental Monitoring and Assessment, 197, 1149. <https://doi.org/10.1007/s10661-025-14584-4>
- Beak, M., Ichii, K., Yamamoto, Y., Wang, R., Zhang, B., Sharma, R. C., & Hiyama, T. (2025). Land cover classification for Siberia leveraging diverse global land cover datasets. Progress in Earth and Planetary Science, 12, 3. <https://doi.org/10.1186/s40645-024-00672-5>
- Gábor, L., Cohen, J., Moudrý, V., & Jetz, W. (2024). Assessing the applicability of binary land-cover variables to species distribution models across multiple grains. Landscape Ecology, 39, 66. <https://doi.org/10.1007/s10980-024-01813-3>
- Marzini, S., Tasser, E., Wellstein, C., Albrich, K., Rammer, W., & Mina, M. (2025). Future expansion of upper forest-grassland ecotone under land-use and climate change in the Eastern Alps. Landscape Ecology, 40, 55. <https://doi.org/10.1007/s10980-025-02070-8>
- Otieno, T. A., Otieno, L. A., Rotich, B., Löhr, K., & Kipkulei, H. K. (2025). Modeling climate change impacts and predicting future vulnerability in the Mount Kenya forest ecosystem using remote sensing and machine learning. Environmental Monitoring and Assessment, 197, 631. <https://doi.org/10.1007/s10661-025-14089-0>
- Ramachandra, T. V., Mondal, T., & Setturu, B. (2023). Relative performance evaluation of machine learning algorithms for land use classification using multispectral moderate resolution data. SN Applied Sciences, 5, 274. <https://doi.org/10.1007/s42452-023-05496-4>
- Turnbull, A., Soto-Berelov, M., & Coote, M. (2024). Delineation and classification of wetlands in the Northern Jarrah Forest, Western Australia using remote sensing and machine learning. Wetlands, 44, 52. <https://doi.org/10.1007/s13157-024-01806-7>
- Valderrama-Landeros, L., Camacho-Cervantes, M., Velázquez-Salazar, S., Villeda-Chávez, E., Flores-Verdugo, F., & Flores-de-Santiago, F. (2025). Detection of an invasive plant (Cissus verticillata) in the largest mangrove system on the eastern Pacific coast—A remote sensing approach. Wetlands Ecology and Management, 33, 13. <https://doi.org/10.1007/s11273-024-10028-x>

Teks lengkap artikel tidak disertakan di repositori ini.
