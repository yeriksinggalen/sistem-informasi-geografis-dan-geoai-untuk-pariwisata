# 14.8 Studi kasus - pengembangan dashboard GeoAI destinasi

Bab 14: Integrasi QGIS, Google Earth Engine, Python, dan WebGIS

Dashboard WebGIS ini menyajikan hasil studi kasus 6.8: 53 daya tarik wisata terdaftar di Denpasar, dengan 52 titik di dalam batas kota dan satu di luarnya.

## Hasil utama

Isi dashboard:

| Fungsi | Keterangan |
| --- | --- |
| Filter | Memilih kecamatan dan status batas |
| Pencarian | Mencari nama atau alamat daya tarik wisata |
| Lapisan kepadatan | Menampilkan atau menyembunyikan hasil KDE seluruh kota |
| Rincian titik | Nama, alamat, status batas, dan koordinat |
| Unduhan | Data titik dan ringkasan dalam CSV |

Batasan: Filter mengubah titik dan daftar, sedangkan lapisan kepadatan tetap menggambarkan seluruh kota. Dashboard tidak memuat data kunjungan, pendapatan, atau prediksi.

## Hasil dan visualisasi

- [WebGIS Denpasar interaktif](case-data/index.html)
- [Screenshot desktop asli](case-data/screenshots/desktop-all.png)
- [Screenshot ponsel asli](case-data/screenshots/phone-all.png)

## Data dan metadata

- [Daftar DTW (CSV)](case-data/data/DTW-53-titik.csv)
- [Metadata dan metode](case-data/README.md)
- [Dataset resmi DTW](https://satudata.denpasarkota.go.id/dataset/sebaran-daya-tarik-wisata-di-kota-denpasar/resource/c67bff74-cec9-490a-9d85-6b61c690645c)
- [Batas RTRW](https://satudata.denpasarkota.go.id/dataset/batas-administrasi-rtrw-kota-denpasar/resource/04e4e582-6ec3-4115-8eda-56bcc78a9f04)

## Kode

- [Logika dashboard (JavaScript)](case-data/dashboard.js)
- [Tampilan dashboard (CSS)](case-data/style.css)
- [Konversi data dari hasil 6.8 (Python)](case-data/build_data.py)

## Referensi ilmiah

- Adreani, L., Bellini, P., Colombo, C., Fanfani, M., Nesi, P., Pantaleo, G., & Pisanu, R. (2024). Implementing integrated digital twin modelling and representation into the Snap4City platform for smart city solutions. Multimedia Tools and Applications, 83, 37121–37146. <https://doi.org/10.1007/s11042-023-16838-0>
- Baltzer, D., Naumann, A., Rosenberg, S., & Haunert, J.-H. (2025). Graph construction and interactive visualization for virtual tours based on redundant panoramic image collections. Journal of Geovisualization and Spatial Analysis, 9, Article 26. <https://doi.org/10.1007/s41651-025-00228-1>
- Forkan, A. R. M., Kang, Y.-B., Marti, F., Banerjee, A., McCarthy, C., Ghaderi, H., Costa, B., Dawod, A., Georgakopolous, D., & Jayaraman, P. P. (2024). AIoT-CitySense: AI and IoT-driven city-scale sensing for roadside infrastructure maintenance. Data Science and Engineering, 9, 26–40. <https://doi.org/10.1007/s41019-023-00236-5>
- Mee, P., Gussy, M., Huntley, P., Kenny, A., Jarratt, T., Kenward, N., Ward, D., & Vaughan, A. (2025). Digital exclusion as a barrier to accessing healthcare: A summary composite indicator and online tool to explore and quantify local differences in levels of exclusion. Universal Access in the Information Society, 24, 1425–1437. <https://doi.org/10.1007/s10209-024-01148-5>
- Palma, M., De Iaco, S., Cappello, C., & Distefano, V. (2024). Tourism composite spatial indicators through variography and geographically weighted principal components analysis. Annals of Operations Research, 342, 1687–1705. <https://doi.org/10.1007/s10479-023-05329-y>
- Seong, K., Jiao, J., Lewis, R. H., Farahi, A., Navrátil, P., Casebeer, N., Davis, B., Jones, J., & Niyogi, D. (2025). Towards a digital twin for smart resilient cities: Real-time fire and smoke tracking and prediction platform for community awareness (FireCom). Computational Urban Science, 5, Article 49. <https://doi.org/10.1007/s43762-025-00212-x>
- Weckmüller, D., Dunkel, A., & Burghardt, D. (2025). Embedding-based multilingual semantic search for geo-textual data in urban studies. Journal of Geovisualization and Spatial Analysis, 9, Article 31. <https://doi.org/10.1007/s41651-025-00232-5>
- Zahtila, M., & Knura, M. (2022). Visualizing point density on geometry objects: Application in an urban area using social media VGI. KN - Journal of Cartography and Geographic Information, 72, 187–200. <https://doi.org/10.1007/s42489-022-00113-7>

Teks lengkap artikel tidak disertakan di repositori ini.
