# Studi kasus 6.8 — konsentrasi daya tarik wisata di Denpasar, Bali (analisis awal)

Bagian contoh Bali ini berfokus pada Kota Denpasar, bukan seluruh provinsi. Dataset resmi 53 titik daya tarik wisata tersedia melalui Satu Data Denpasar, berdasarkan Keputusan Wali Kota No. 188.45/966/HK/2020. Batas RTRW Kota Denpasar dipublikasikan 10 November 2022. Analisis menggunakan koordinat resmi yang didistribusikan, bukan titik rekaan.

## Sumber
- Titik DTW, metadata dan lisensi Other (Public Domain): https://satudata.denpasarkota.go.id/dataset/sebaran-daya-tarik-wisata-di-kota-denpasar/resource/c67bff74-cec9-490a-9d85-6b61c690645c .
- Batas RTRW, metadata dan lisensi Other (Public Domain): https://satudata.denpasarkota.go.id/dataset/batas-administrasi-rtrw-kota-denpasar/resource/04e4e582-6ec3-4115-8eda-56bcc78a9f04 .
- Data fasilitas agregat kandidat (belum digunakan): https://satudata.denpasarkota.go.id/en/dataset/jumlah-akomodasi-pariwisata-di-kota-denpasar-tahun-2023/resource/a01151cb-a53c-4a78-b858-0eae99a81627 . Metadata portal berlabel 2023, nama unduhan 2022, dan worksheet tidak menunjukkan tahun; perlu konfirmasi. Data berisi jenis, unit, kamar secara agregat tanpa koordinat. Tidak digunakan untuk KDE dan tidak didistribusikan dalam paket analisis ini.
 
## Hasil dan metode
Dari 53 lokasi, semua koordinat unik sampai pembulatan milimeter pada UTM 50S. Hasil overlay 52 titik berada dalam batas RTRW, dan satu lokasi Estuari Dam Tukad Badung berada di luar batas (tidak dihapus dari layer titik, tetapi dikeluarkan dari KDE). Pembagian 52 titik di dalam batas: Denpasar Selatan 24, Denpasar Timur 18, Denpasar Utara 6, Denpasar Barat 4. Luas planar dan rasio DTW per km² tersedia dalam CSV.

KDE Gaussian dengan bandwidth 1 km, grid 250 m, bobot 1 per titik. Rumus densitas di pusat sel (per km²) adalah jumlah exp(−d²/(2h²))/(2πh²) dikali 1.000.000 m²/km². Permukaan ditampilkan terbatas pada batas kota; tidak memakai koreksi tepi. Nilai maksimum grid sekitar 1,454 titik/km²; bandwidth eksploratif, bukan pilihan hasil optimasi. Kepadatan titik registrasi tidak mengukur kunjungan, kapasitas, pendapatan, kualitas layanan atau konsentrasi fasilitas hotel. Data hanya untuk periode penetapan sumber, bukan sensus terkini.


## Atribusi dan pemeriksaan
Dinas Pariwisata Kota Denpasar dan Dinas PUPR Kota Denpasar, Portal Satu Data Denpasar, lisensi metadata Other (Public Domain). Olahan penulis, 2026. Endpoint CKAN dan ZIP sumber diuji kembali 22 Desember 2026; kedua hash cocok dengan input asli. ZIP asli tersedia dari penyedia; gunakan kedua link sumber di atas. File publik berisi hasil turunan dan CSV bersih, bukan metadata workstation pihak ketiga.

## Tata letak peta
Lembar A3 dibuat dengan QGIS 4.4.0, skala 1:100.000, EPSG:32750. Sumber data pada peta: RBI 1:25.000 (jalan, sungai, garis pantai, toponim); nama wilayah BIG edisi Juni 2026; titik DTW dan batas RTRW Satu Data Denpasar. Data dasar diakses 22 Desember 2026. Tata letak mengacu pada SNI 19-6727-2002 yang disesuaikan untuk peta tematik, dan bukan pernyataan sertifikasi SNI. Batas wilayah sebagian indikatif dan bukan rujukan resmi. Skrip dan tautan sumber: [skrip-peta](../../../skrip-peta/README.md).
