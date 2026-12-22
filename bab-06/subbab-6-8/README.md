# 6.8 Studi kasus - konsentrasi daya tarik wisata di Kota Denpasar, Bali

Bab 06: Statistika Spasial dan Pola Distribusi Pariwisata

Data resmi 53 daya tarik wisata (DTW) Kota Denpasar dan batas RTRW diolah dengan kernel density estimation. Perhitungan memakai 52 titik yang berada di dalam batas kota.

## Hasil utama

Daya tarik wisata menurut kecamatan:

| Kecamatan | Jumlah DTW | Luas (km²) | DTW per km² |
| --- | --- | --- | --- |
| Denpasar Selatan | 24 | 49,90 | 0,481 |
| Denpasar Timur | 18 | 25,94 | 0,694 |
| Denpasar Utara | 6 | 26,70 | 0,225 |
| Denpasar Barat | 4 | 23,47 | 0,170 |

Batasan: Kepadatan titik tertinggi sekitar 1,454 titik per km². Angka ini menggambarkan titik terdaftar, bukan jumlah kunjungan, pendapatan, atau mutu layanan.

## Hasil dan visualisasi

- [Peta KDE Denpasar (PNG)](case-data/Denpasar-Layout.png)
- [Peta KDE (PDF)](case-data/Denpasar-Layout.pdf)
- [Ringkasan kecamatan (CSV)](case-data/Ringkasan-kecamatan.csv)
- [Hasil KDE (GeoTIFF)](case-data/Denpasar-KDE.tif)

## Data dan metadata

- [53 DTW resmi dan status overlay (CSV)](case-data/DTW-53-titik.csv)
- [Metadata, sumber, dan batasan](case-data/README.md)
- [Dataset DTW asli](https://satudata.denpasarkota.go.id/dataset/sebaran-daya-tarik-wisata-di-kota-denpasar/resource/c67bff74-cec9-490a-9d85-6b61c690645c)
- [Batas RTRW asli](https://satudata.denpasarkota.go.id/dataset/batas-administrasi-rtrw-kota-denpasar/resource/04e4e582-6ec3-4115-8eda-56bcc78a9f04)

## Kode

- [KDE Python NumPy/GDAL](case-data/process.py)
- [Layout PyQGIS](case-data/layout.py)
- [Tata letak peta A3, PyQGIS 4.4](../../skrip-peta/peta_denpasar.py)

## Referensi ilmiah

- Contu, G., Frigau, L., & Ortu, M. (2023). VGLM proportional odds model to infer hosts’ Airbnb performance. Quality & Quantity, 57, 4069–4094. <https://doi.org/10.1007/s11135-022-01550-2>
- Kirchner, S., & Pohl, S. C. (2024). Selling out the city? Airbnb’s amateur and professional listings across cities, time, and hotspots. Berliner Journal für Soziologie, 34, 581–609. <https://doi.org/10.1007/s11609-024-00542-3>
- Lagarias, A., & Stratigea, A. (2023). Coastalization patterns in the Mediterranean: A spatiotemporal analysis of coastal urban sprawl in tourism destination areas. GeoJournal, 88, 2529–2552. <https://doi.org/10.1007/s10708-022-10756-8>
- Li, P., Yu, Y., Wang, Z., & Zhang, F. (2024). Analysis of the external attraction of Shanghai urban functions based on the travel characteristics. Urban Informatics, 3, Article 11. <https://doi.org/10.1007/s44212-024-00041-z>
- Pérez-Rodríguez, J. V., Rachinger, H., & Suárez-Vega, R. (2024). Is peer-to-peer demand cointegrated at the listing level? Empirical Economics, 66, 2249–2275. <https://doi.org/10.1007/s00181-023-02522-7>
- Quattrone, G., Kusek, N., & Capra, L. (2022). A global-scale analysis of the sharing economy model – an AirBnB case study. EPJ Data Science, 11, Article 36. <https://doi.org/10.1140/epjds/s13688-022-00349-3>
- Törnberg, P. (2022). Platform placemaking and the digital urban culture of Airbnbification. Urban Transformations, 4, Article 3. <https://doi.org/10.1186/s42854-022-00032-w>
- Weng, G., Li, H., & Li, Y. (2023). The temporal and spatial distribution characteristics and influencing factors of tourist attractions in Chengdu-Chongqing economic circle. Environment, Development and Sustainability, 25, 8677–8698. <https://doi.org/10.1007/s10668-022-02418-z>

Teks lengkap artikel tidak disertakan di repositori ini.
