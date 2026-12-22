# Studi kasus 3.8: inventarisasi daya tarik wisata di Pangandaran dan Ciamis

## Sumber
- Titik daya tarik wisata: SISParnas, Kementerian Pariwisata, https://sisparnas.kemenpar.go.id/datapanel?scope=dtw , diakses 19 Desember 2026.
- Batas kabupaten: Badan Informasi Geospasial, https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH/BATAS_WILAYAH/MapServer/12 , edisi 2024 (Pangandaran) dan 2022 (Ciamis).

Data titik dan batas adalah publikasi pemerintah yang dapat diakses umum. Data disertakan untuk kepentingan riset dan pembelajaran dengan mencantumkan sumbernya. Lisensi terbuka khusus untuk data titik belum dikonfirmasi, sehingga pemakaian lain perlu dirujuk langsung ke penyedianya.

## Metode dan hasil
Dari 111 rekaman, 92 berada di dalam batas kedua kabupaten: 61 dari 64 rekaman Pangandaran dan 31 dari 47 rekaman Ciamis. Sebanyak 19 rekaman lain berada di luar batas, tidak dipetakan, dan tidak disertakan dalam berkas data. 

## Batasan
Berada di dalam batas tidak membuktikan bahwa posisi titik akurat. Daftar ini bukan sensus daya tarik wisata. 

## Berkas dan reproduksi
- `Layout.png` dan `Layout.pdf`: peta hasil, EPSG:32749.
- `Ringkasan.csv`: jumlah titik per kategori.
- `data/Daftar-Titik-DTW.csv` dan `data/Titik-DTW.geojson`: 92 titik beserta tautan profil SISParnas.
- `data/Batas-Wilayah.geojson`: batas kabupaten, koordinat dibulatkan enam desimal.
- `kode/ringkasan.py`: memeriksa ulang posisi titik terhadap batas dan menghitung ringkasan. Jalankan `python3 ringkasan.py ../data` dari folder `kode`.

