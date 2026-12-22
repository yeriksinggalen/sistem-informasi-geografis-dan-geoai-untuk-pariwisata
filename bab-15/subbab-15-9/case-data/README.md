# Studi kasus 15.9 — Audit bukti sistem GeoAI destinasi Denpasar

Audit independen atas dashboard lokal WebGIS 14.8. Tidak mengubah HTML/CSS/JavaScript, data asli, naskah, maupun publikasi. Bukan audit hukum, sertifikasi WCAG, atau pengesahan operasional. Tidak ada model AI prediktif di dashboard.

## Isi paket
- Audit Sistem GeoAI Destinasi Denpasar.docx dan PDF: tabel bukti 14 kriteria, 2 halaman.
- Register-klaim.csv: tabel audit dan locator bukti, status PASS/PARTIAL/FAIL/PENDING.
- hasil-audit.json: hasil cek otomatis, sensitivitas KDE, SHA-256 versi audit.
- source-metadata-check.json: empat pemeriksaan ulang endpoint metadata resmi yang mengalami timeout (bukti ketidakpastian, bukan bukti data tidak sah).
- audit.py: skrip baca-saja untuk input, dengan GDAL/OGR, NumPy, Python 3 dan Node.js.
- report.py: menyusun Word dan CSV dari temuan; memakai python-docx.

Paket dashboard asal (Lib ID dilaporkan koordinator: libfile_fdd94ddbce3481918dcde7e647b3f0a1) perlu diekstrak secara terpisah. Versi input diidentifikasi dengan SHA-256 setiap berkas di hasil-audit.json. Jalankan:

    /usr/bin/python3 audit.py /lokasi/dashboard-14.8 hasil-audit-ulang.json

Skrip menjalankan validasi DBF asli terhadap CSV dan JS, membentuk batas kota dari 46 poligon asli, menghitung kembali posisi dan status titik, serta KDE Gaussian dan mask secara independen. Kode sumber diperiksa secara statis; tidak menjalankan browser atau memalsukan bukti screenshot. Hasil uji browser desktop/ponsel dicatat dari laporan koordinator yang telah menguji dashboard terpisah. QA.json di paket yang diaudit masih berstatus pending browser; ketidaksesuaian dokumentasi dicatat sebagai FAIL, bukan kegagalan fungsi browser yang sudah diuji.

## Hasil
6 PASS, 6 PARTIAL, 1 FAIL, 1 PENDING (bukan skor kepatuhan). Semua 53 titik selaras dengan sumber; 52 masuk perhitungan, satu hanya ~8,82 m di luar batas. 2019 sel raster terhadap perhitungan ulang independen memiliki galat maksimum ~5,79×10⁻⁸ DTW/km²; mask tidak berbeda. Hasil JS terhadap raster berbeda paling besar ~4,99×10⁻⁷ akibat pembulatan. Sensitivitas bandwidth 0,5/1/2 km menggeser besar/lokasi puncak. Integral KDE 1 km di batas kota ~38,27 dari 52 titik, efek tepi sekitar 26,4%; bukan estimasi hilangnya 14 objek atau jumlah pengunjung. Inventaris 2020 dan batas 2022 tidak mewakili kondisi sekarang; kelengkapan pengguna, aksesibilitas dan lisensi aktual tetap perlu verifikasi.

Sumber titik dan batas dicatat pada README dashboard dan sumber asli: 
- https://geoportal.denpasarkota.go.id/id/dataset/sebaran-daya-tarik-wisata-di-kota-denpasar/resource/c67bff74-cec9-490a-9d85-6b61c690645c
- https://geoportal.denpasarkota.go.id/dataset/batas-administrasi-rtrw-kota-denpasar/resource/04e4e582-6ec3-4115-8eda-56bcc78a9f04

Jangan menggunakan audit ini untuk menyatakan sertifikasi hukum, kesiapan produksi atau penelitian fairness model yang tidak ada.

## Addendum — fase 2 (remediasi dilaporkan koordinator)
Fase awal tetap utuh di tabel audit, register klaim dan hasil-audit.json. Addendum FR Audit 15.9.docx/PDF, Register-remediasi.csv dan hasil-remediasi-fase2.json mencatat status setelah perbaikan pada Mac berdasarkan bukti yang dilaporkan koordinator. QA.json telah diperbarui merujuk QA-Mac.json; Chrome desktop 1440×1000 serta ponsel 390×844 dilaporkan lulus ulang dengan empat screenshot. aria-live=polite dan aria-atomic=true pada selected count/detail ditambahkan. Auditor cloud tidak membuka berkas pasca-remediasi atau mengulangi browser test. Status A12 yang sebelumnya FAIL menjadi PASS menurut laporan koordinator; A11 masih PARTIAL, A14 masih PENDING. Rekap gabungan fase 2: 7 PASS, 6 PARTIAL, 0 FAIL, 1 PENDING, bukan skor mutu atau sertifikasi. Ketiadaan uji screen-reader aktual, pengguna dan deployment tetap dicatat.

## Pembaruan status sumber
Setelah fase audit lokal selesai, pemeriksaan ulang 22 Desember 2026 memperoleh CKAN HTTP 200 dan SHA-256 ZIP cocok dengan kedua input asli. Ini memperkuat ketertelusuran data publik; tidak mengubah skor historis fase 1/2 atau membuktikan aksesibilitas pengguna. Dashboard publik dapat diakses melalui subbab 14.8.
