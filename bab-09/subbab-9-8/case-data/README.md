# Studi kasus 9.8 – Deteksi bangunan sekitar Malioboro

Data poligon oleh Microsoft Global ML Building Footprints: https://github.com/microsoft/GlobalMLBuildingFootprints (CDLA Permissive 2.0, https://cdla.dev/permissive-2-0/). Tile Indonesia quadkey 310013122 dari indeks arsip 2026-02-03; URL dan upload date pada tile-metadata.json. Dataset berupa hasil segmentasi semantik model penyedia dan poligonisasi; bukan model baru yang dilatih oleh penulis. Tanggal citra lokal tidak diketahui.

Seleksi centroid di jendela 110.355–110.375 BT, 7.805–7.780 LS, 5.159 poligon. Luas tapak dihitung UTM 49S; kelas luas eksploratif. Tidak ada confidence/height yang tercatat pada subset (-1 dinormalisasi ke null). Penanda wisata terpisah: UNESCO https://whc.unesco.org/en/list/1671/maps serta titik indikatif Museum Benteng Vredeburg https://www.wikidata.org/wiki/Q126126116; fungsi bangunan tidak disimpulkan dari poligon Microsoft. Inset Natural Earth.

Bukti hanya menunjukkan output deteksi penyedia dan perbandingan penanda; akurasi lokal perlu survei/rujukan citra independen.

## Berkas dan reproduksi
- `Layout.png` dan `.pdf`: peta hasil.
- `Summary.csv` dan `data/Summary.json`: jumlah bangunan per kelas luas.
- `data/Building-Footprints.geojson`: 5.159 tapak bangunan hasil seleksi. Data turunan Microsoft Global ML Building Footprints, CDLA Permissive 2.0.
- `data/ROI.geojson` dan `data/Penanda-Wisata.geojson`: jendela analisis dan penanda wisata.
- `data/tile-metadata.json`: alamat dan tanggal data sumber.
- `kode/process.py`: seleksi bangunan dan perhitungan luas.

Skrip membaca dan menulis berkas di foldernya sendiri. Karena itu, salin isi `kode/` dan `data/` ke satu folder kerja yang baru sebelum menjalankannya. Data sumber diunduh dari alamat di `tile-metadata.json` dengan nama `building-tile.csv.gz`. Skrip memerlukan Shapely dan pyproj.
