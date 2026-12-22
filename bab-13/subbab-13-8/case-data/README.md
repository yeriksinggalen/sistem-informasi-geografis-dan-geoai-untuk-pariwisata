# Studi kasus 13.8: paparan daya tarik wisata terhadap banjir sungai di Pangandaran dan Ciamis

## Sumber
- Titik daya tarik wisata: SISParnas, Kementerian Pariwisata, https://sisparnas.kemenpar.go.id/datapanel?scope=dtw , diakses 19 Desember 2026.
- Batas kabupaten: Badan Informasi Geospasial, https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH/BATAS_WILAYAH/MapServer/12 , edisi 2024 (Pangandaran) dan 2022 (Ciamis).
- Peta bahaya banjir sungai: Copernicus Emergency Management Service / Joint Research Centre (© European Union), Global River Flood Hazard Maps v2.1.2, periode ulang 100 tahun, https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-GLOFAS/flood_hazard/ ; ODbL 1.0 https://opendatacommons.org/licenses/odbl/1-0/ .

Data titik dan batas adalah publikasi pemerintah yang dapat diakses umum. Data disertakan untuk kepentingan riset dan pembelajaran dengan mencantumkan sumbernya. Lisensi terbuka khusus untuk data titik belum dikonfirmasi, sehingga pemakaian lain perlu dirujuk langsung ke penyedianya.

## Metode dan hasil
Dari 111 rekaman, 92 berada di dalam batas kedua kabupaten: 61 dari 64 rekaman Pangandaran dan 31 dari 47 rekaman Ciamis. Sebanyak 19 rekaman lain berada di luar batas, tidak dipetakan, dan tidak disertakan dalam berkas data. Setiap titik kemudian dicocokkan dengan piksel model banjir: 3 titik memiliki kedalaman genangan menurut model, 2 jatuh pada perairan permanen, 2 pada piksel yang ditandai meragukan, dan 85 tanpa nilai model.

## Batasan
Berada di dalam batas tidak membuktikan bahwa posisi titik akurat. Daftar ini bukan sensus daya tarik wisata. Tanpa nilai model tidak berarti aman. Model berskala global ini bukan catatan kejadian banjir.

## Berkas dan reproduksi
- `Layout.png` dan `Layout.pdf`: peta hasil, EPSG:32749.
- `Ringkasan.csv`: jumlah titik per kategori.
- `data/Daftar-Titik-DTW.csv` dan `data/Titik-DTW.geojson`: 92 titik beserta tautan profil SISParnas, kedalaman model, dan penanda kategori.
- `data/Batas-Wilayah.geojson`: batas kabupaten, koordinat dibulatkan enam desimal.
- `kode/ringkasan.py`: memeriksa ulang posisi titik terhadap batas dan menghitung ringkasan. Jalankan `python3 ringkasan.py ../data` dari folder `kode`.
Pengambilan nilai dari raster JRC tidak termasuk dalam skrip; nilainya sudah tersimpan di berkas data.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:400.000, EPSG:32749. Sumber data pada peta: RBI 1:25.000 (jalan, rel, sungai, garis pantai, toponim, disaring); batas wilayah BIG edisi Juni 2026; titik SISParnas; JRC/CEMS GloFAS v2.1.2 RP100. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
