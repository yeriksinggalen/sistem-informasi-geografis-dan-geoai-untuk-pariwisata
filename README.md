# Sistem Informasi Geografis dan GeoAI untuk Pariwisata

Repositori pendamping buku referensi Dr. Yerik Afrianto Singgalen, M.Si., M.Kom.

## Data and Software Availability
Repositori ini memuat hasil, data olahan, metadata, dan kode untuk 15 studi kasus, serta daftar referensi untuk 106 subbab. Setiap studi kasus memiliki README yang mencatat sumber data, lisensi, metode, batasan, dan cara mengulang analisis.

Beberapa hal perlu diperhatikan:
- Titik daya tarik wisata pada 3.8 dan 13.8 berasal dari SISParnas, Kementerian Pariwisata, dan batas wilayahnya dari BIG. Cantumkan sumber tersebut jika memakainya.
- Studi kasus 4.8, 7.8, dan 10.8 dihitung dengan Python, lalu diperiksa silang di Google Earth Engine. Perbandingan hasilnya ada di halaman masing-masing.
- Semua hasil bersifat eksploratif untuk pembelajaran dan belum divalidasi di lapangan.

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
Hanya data dan kode yang boleh disebarkan ulang yang disertakan. Lisensi setiap data tercantum pada README studi kasusnya. Artikel berlisensi langganan tidak diunggah; daftar referensi hanya memuat tautan DOI. Data pribadi, kredensial, dan lokasi sensitif tidak disertakan.

## Portal pendamping
Situs statis ini terdiri atas beranda, 15 halaman bab, dan 136 halaman subbab. Ilustrasi di `assets/images` adalah gambar konseptual buatan AI, bukan peta atau bukti analisis. Keterangannya ada di `assets/image-prompts.json`.

### Memperbarui isi
Halaman bab, halaman subbab, dan README-nya disusun oleh skrip. Jangan menyunting halaman itu langsung, karena perubahannya akan tertimpa. Ubah sumbernya:

| Berkas | Isi |
| --- | --- |
| `assets/outline.json` | Judul bab dan subbab, kelompok, deskripsi bab |
| `assets/ringkasan.json` | Pokok bahasan 91 subbab konsep |
| `assets/bagan.json` | Bagan subbab konsep dan subbab 15.9: berkas, judul, teks alternatif |
| `assets/kasus.json` | Pengantar, gambar, tabel, dan batasan studi kasus |
| `assets/resources.json` | Tautan hasil, data, kode, dan referensi |

Setelah itu jalankan:

```
python3 tools/build_site.py
```

Skrip berhenti jika ada berkas yang ditautkan tetapi tidak ditemukan. Teks beranda di luar daftar bab dan daftar studi kasus disunting langsung di `index.html`. README di dalam folder `case-data` juga disunting langsung.

### Meninjau secara lokal
Jalankan `python3 -m http.server 8080` di folder repositori, lalu buka `http://localhost:8080/`.

### Tautan tetap
Kode QR di buku mengarah ke folder subbab dengan pola `bab-01/subbab-1-8/`. Jangan mengubah nama folder itu.
