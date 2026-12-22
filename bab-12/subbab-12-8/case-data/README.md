# Studi kasus 12.8 — Komodo, Padar, Rinca (2021)

## Sumber
- ESA WorldCover 10 m 2021 v200. Zanaga, D., Van De Kerchove, R., Daems, D., De Keersmaecker, W., Brockmann, C., Kirches, G., Wevers, J., Cartus, O., Santoro, M., Fritz, S., Lesiv, M., Herold, M., Tsendbazar, N. E., Xu, P., Ramoino, F., & Arino, O. (2022). ESA WorldCover 10 m 2021 v200. https://doi.org/10.5281/zenodo.7254221. CC BY 4.0. Tile S09E117 unduhan resmi: https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S09E117_Map.tif. Petunjuk produk: https://worldcover2021.esa.int/data/docs/WorldCover_PUM_V2.0.pdf. © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
- Inset garis besar Indonesia: Natural Earth Admin-0 Countries, 1:110 juta, public domain. https://naturalearth.s3.amazonaws.com/110m_cultural/ne_110m_admin_0_countries.zip; ketentuan https://www.naturalearthdata.com/about/terms-of-use/.
- UNESCO World Heritage Centre, *Komodo National Park* (609), https://whc.unesco.org/en/list/609/ dan https://whc.unesco.org/document/191588 (lokasi dan pulau utama). Batas hukum tidak didigitasi atau diklaim. Nama pulau pada peta ditentukan sebagai label representatif interior, bukan lokasi satwa, fasilitas atau kunjungan.

## Metode
1. Potong raster WorldCover asli pada 119,30–119,87 BT dan 8,88–8,38 LS (jendela kajian).
2. Reproyeksi nearest-neighbor ke EPSG:32750 (UTM 50S), grid 10 m. Kode 0 (NoData) dan 80 (perairan permanen) dikeluarkan dari perhitungan daratan.
3. Gunakan connected-components 8 tetangga berdasarkan kelas darat; identifikasi tiga komponen utama melalui titik interior pulau yang tertera pada JSON. Kelas per komponen dihitung dari piksel. Area = piksel × 100 m² ÷ 1.000.000. Persentase = piksel kelas ÷ total piksel komponen × 100. Layer Komodo-3-Pulau-ID.tif memungkinkan audit mask.
4. Kategori *pohon* (10), *padang rumput* (30) dll. mengikuti WorldCover. Sebagian kecil daratan terputus atau piksel pesisir dapat tidak masuk komponen. Luas peta hasil klasifikasi/segmentasi tidak boleh disamakan dengan luas resmi pulau/taman nasional.

## Ringkasan yang dapat digunakan
Komodo: sekitar 320,4 km² daratan terklasifikasi, pohon 45,1%, padang rumput 53,7%; Padar: 13,7 km², pohon 3,2%, rumput 93,1%; Rinca: 204,8 km², pohon 62,4%, rumput 35,9% (hasil olahan; bukan luas resmi). Proporsi rumput tinggi pada Padar bukan otomatis degradasi, melainkan dapat mencerminkan bentang savana/vegetasi alami yang dideskripsikan UNESCO. Dataset satu tahun tidak menunjukkan tren, kualitas ekosistem, distribusi komodo, kapasitas pengunjung, atau dampak pariwisata. Rekomendasi riset lanjutan: validasi tutupan di lapangan, pemantauan waktu berbeda dengan metode konsisten, data jalur resmi serta statistik pengunjung; analisis konservasi harus ditinjau bersama pengelola. Jangan menyimpulkan batas kuota atau zonasi dari klasifikasi ini.

## Berkas dan reproduksi
- `Output/Komodo-Layout.png` dan `.pdf`: peta hasil.
- `Output/Tutupan-Lahan-Per-Pulau.csv` dan `data/Ringkasan.json`: luas dan persentase setiap kelas per pulau.
- `data/WorldCover-Komodo-10m.tif`: tutupan lahan pada jendela kajian, EPSG:32750. Turunan ESA WorldCover 2021 v200, CC BY 4.0.
- `data/Komodo-3-Pulau-ID.tif`: penanda pulau. Nilai 1 Komodo, 2 Padar, 3 Rinca.
- `kode/process.py`: pemotongan raster dan perhitungan luas.

Untuk mengulang, buat folder kerja dengan subfolder `Script`, `Data`, dan `Output`. Simpan `process.py` di `Script`, lalu unduh tile WorldCover dari tautan di atas ke `Data/WorldCover-source.tif`. Skrip memerlukan GDAL, NumPy, dan SciPy.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:250.000, EPSG:32750. Sumber data pada peta: RBI 1:25.000 (garis pantai, toponim); ESA WorldCover 2021. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
