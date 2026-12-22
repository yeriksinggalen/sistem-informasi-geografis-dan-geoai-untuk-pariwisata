# 13.8 Studi kasus - paparan daya tarik wisata di Pangandaran dan Ciamis

Bab 13: GeoAI, Risiko Bencana, dan Ketahanan Destinasi

Sebanyak 92 daya tarik wisata di Pangandaran dan Ciamis ditapis dengan peta bahaya banjir sungai JRC untuk periode ulang 100 tahun.

## Hasil utama

Hasil penapisan pada 92 titik:

| Kategori | Jumlah titik |
| --- | --- |
| Memiliki kedalaman genangan menurut model | 3 |
| Jatuh pada perairan permanen | 2 |
| Piksel meragukan | 2 |
| Tanpa nilai model | 85 |

Batasan: Tanpa nilai model tidak berarti aman. Peta ini adalah model skala global, bukan catatan kejadian banjir, dan tidak memuat bahaya lain seperti tsunami atau longsor.

## Hasil dan visualisasi

- [Peta penapisan bahaya banjir (PNG)](case-data/Layout.png)
- [Peta penapisan bahaya banjir (PDF)](case-data/Layout.pdf)
- [Jumlah titik per kategori (CSV)](case-data/Ringkasan.csv)

## Data dan metadata

- [Daftar 92 daya tarik wisata (CSV)](case-data/data/Daftar-Titik-DTW.csv)
- [Titik daya tarik wisata (GeoJSON)](case-data/data/Titik-DTW.geojson)
- [Batas kabupaten BIG (GeoJSON)](case-data/data/Batas-Wilayah.geojson)
- [Metode, sumber, dan lisensi](case-data/README.md)
- [SISParnas, Kementerian Pariwisata](https://sisparnas.kemenpar.go.id/datapanel?scope=dtw)
- [Peta bahaya banjir sungai global, JRC](https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-GLOFAS/flood_hazard/)

## Kode

- [Pemeriksaan batas dan ringkasan (Python)](case-data/kode/ringkasan.py)
- [Tata letak peta A3, PyQGIS 4.4](../../skrip-peta/peta_banjir_ciamis.py)

## Referensi ilmiah

- Abe, M., & Adriaens, P. (2025). Assessment of corporate financial flood risks due to property damage and business interruption loss. International Journal of Disaster Risk Science, 16, 464–480. <https://doi.org/10.1007/s13753-025-00638-1>
- Akcin, H., & Kose, R. T. (2024). Disaster risk assessment of fluvial and pluvial flood using the Google Earth Engine platform: A case study for the Filyos River Basin. PFG – Journal of Photogrammetry, Remote Sensing and Geoinformation Science, 92, 353–366. <https://doi.org/10.1007/s41064-024-00277-z>
- Hermawan, E., Risyanto, R., Purwaningsih, A., Ratri, D. N., Ridho, A., Harjana, T., Andarini, D. F., Satyawardhana, H., & Sujalu, A. P. (2025). Characteristics of mesoscale convective systems and their impact on heavy rainfall in Indonesia’s new capital city, Nusantara, in March 2022. Advances in Atmospheric Sciences, 42, 342–356. <https://doi.org/10.1007/s00376-024-4102-1>
- Putiamini, S., Mulyani, M., Patria, M. P., Soesilo, T. E. B., & Karsidi, A. (2022). Social vulnerability of coastal fish farming community to tidal (Rob) flooding: A case study from Indramayu, Indonesia. Journal of Coastal Conservation, 26, Article 7. <https://doi.org/10.1007/s11852-022-00854-7>
- Sa’adi, Z., Rohmat, F. I. W., Stamataki, I., Shahid, S., Iqbal, Z., Yaseen, Z. M., Alias, N. E., Yusop, Z., Noor, Z. Z., Kemarau, R. A., & Shiru, M. S. (2025). Assessing the temporal reliability of CMIP6 GCMs in projecting future rainfall for the Majalaya Basin, West Java. Natural Hazards, 121, 19681–19722. <https://doi.org/10.1007/s11069-025-07592-7>
- Trinh, M. X., & Molkenthin, F. (2021). Flood hazard mapping for data-scarce and ungauged coastal river basins using advanced hydrodynamic models, high temporal-spatial resolution remote sensing precipitation data, and satellite imageries. Natural Hazards, 109, 441–469. <https://doi.org/10.1007/s11069-021-04843-1>
- Vojtek, M., Moradi, S., Petroselli, A., & Vojteková, J. (2025). Comparative analysis of hydraulic and GIS-based Height Above the Nearest Drainage model for fluvial flood hazard mapping: A case of the Gidra River, Slovakia. Stochastic Environmental Research and Risk Assessment, 39, 2657–2675. <https://doi.org/10.1007/s00477-025-02988-0>
- Yamamoto, K., Sayama, T., & Apip. (2021). Impact of climate change on flood inundation in a tropical river basin in Indonesia. Progress in Earth and Planetary Science, 8, Article 5. <https://doi.org/10.1186/s40645-020-00386-4>

Teks lengkap artikel tidak disertakan di repositori ini.
