# Sistem Informasi Geografis dan GeoAI untuk Pariwisata

Repositori pendamping buku referensi Dr. Yerik Afrianto Singgalen, M.Si., M.Kom.

## Data and Software Availability
Repositori ini sedang disusun untuk menopang transparansi analisis spasial. Dataset legal, metadata, skrip QGIS/Python/GEE, versi perangkat lunak, instruksi reproduksi, dan tautan sumber akan ditambahkan pada bab serta subbab terkait setelah diverifikasi. Tidak ada data penelitian yang diklaim sudah tersedia jika foldernya masih berstatus dalam persiapan.

## Struktur buku
- [Bab 01: Sistem Informasi Geografis dan GeoAI dalam Pariwisata](bab-01/)
- [Bab 02: Model Data Geospasial dan Kartografi Digital](bab-02/)
- [Bab 03: Akuisisi, Integrasi, dan Manajemen Data Pariwisata](bab-03/)
- [Bab 04: Penginderaan Jauh dan Pengolahan Citra Satelit](bab-04/)
- [Bab 05: Analisis Spasial dalam Perencanaan Pariwisata](bab-05/)
- [Bab 06: Statistika Spasial dan Pola Distribusi Pariwisata](bab-06/)
- [Bab 07: Analisis Lingkungan dan Ekstraksi Fitur Spasial](bab-07/)
- [Bab 08: Machine Learning untuk Analisis Geospasial](bab-08/)
- [Bab 09: Deep Learning dan Computer Vision Geospasial](bab-09/)
- [Bab 10: Analisis Spasiotemporal dan Pemodelan Prediktif](bab-10/)
- [Bab 11: Mobilitas Wisatawan, Aksesibilitas, dan Optimasi Rute](bab-11/)
- [Bab 12: GeoAI untuk Pariwisata Berkelanjutan](bab-12/)
- [Bab 13: GeoAI, Risiko Bencana, dan Ketahanan Destinasi](bab-13/)
- [Bab 14: Integrasi QGIS, Google Earth Engine, Python, dan WebGIS](bab-14/)
- [Bab 15: Tata Kelola, Etika, dan Masa Depan GeoAI dalam Pariwisata](bab-15/)

## Hak akses dan lisensi
Hanya data dan kode yang memiliki izin redistribusi akan disertakan. Artikel berlisensi akses berlangganan tidak diunggah. Setiap dataset akan mencantumkan sumber dan lisensinya. Data pribadi, kredensial, token, lokasi sensitif, serta direktori kerja lokal tidak disertakan.

## Studi kasus dan akses dari buku
Setiap studi kasus akan memiliki tangkapan layar hasil aktual di buku, tautan langsung ke folder subbab, dan kode QR dengan tujuan yang sama. Folder tersebut akan memuat data yang boleh didistribusikan, metadata dan tautan sumber asli, skrip, proyek QGIS, layout, hasil analisis lengkap, serta petunjuk reproduksi. Jika hak redistribusi terbatas, hanya sumber dan petunjuk memperoleh data yang disediakan. Status dalam persiapan bukan bukti bahwa analisis sudah selesai.

## Portal pendamping
Situs statis ini memiliki beranda, halaman 15 bab dan 136 subbab, serta navigasi kasus. Semua ilustrasi pada assets/images merupakan kreasi AI konseptual, bukan peta resmi atau bukti analisis. Sumber ilustrasi dicatat pada assets/image-prompts.json. Jangan menggunakan ilustrasi ini sebagai bukti hasil studi kasus.

### Menjalankan portal untuk peninjauan lokal
Di dalam folder repositori, jalankan `python3 -m http.server 8080` lalu buka `http://localhost:8080/`.

### Publikasi GitHub Pages
Setelah seluruh file diunggah ke branch main, aktifkan Settings → Pages → Build and deployment → Deploy from a branch → main / (root). Periksa URL produksi dari GitHub Pages secara langsung sebelum membuat dan menanam QR dalam buku. Jangan mengubah slug bab/subbab setelah QR dicetak. Folder subbab menggunakan pola `bab-01/subbab-1-8/`, dan seterusnya.
 
### Memperbarui data tanpa mengubah URL
Untuk setiap subbab:
1. Simpan data yang memiliki hak redistribusi, kode/proyek, keluaran hasil, dan metadata sumber di folder subbab terkait.
2. Perbarui README di folder tersebut. Tambahkan tautan sumber bagi data yang harus diperoleh dari penyedia.
3. Perbarui assets/resources.json menggunakan kunci, misalnya `bab-01/subbab-1-8`, dengan grup `hasil`, `data`, `kode`, dan `referensi`. Masing-masing berisi array objek dengan `title`, `url` (URL absolut HTTPS atau jalur relatif dari assets/resources.json), dan `note` opsional.
4. Setelah verifikasi hasil, hapus status "Dalam persiapan" pada halaman terkait dan pastikan tautan/QR sesuai.
5. Cantumkan data/model/parameter yang sebenarnya, bukan screenshot ilustrasi atau data simulasi tak berlabel.


## Keluaran analisis awal
Enam studi kasus sudah menampilkan peta QGIS dan ringkasan hasil yang diperiksa. Materi ini masih dalam sinkronisasi dengan naskah buku. Dataset/kode yang dapat didistribusikan akan ditambahkan bertahap setelah pemeriksaan reproduksibilitas dan hak akses.
