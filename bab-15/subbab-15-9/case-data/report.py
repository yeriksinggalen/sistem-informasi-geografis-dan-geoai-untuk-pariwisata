from pathlib import Path
import json,csv
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
r=Path(__file__).resolve().parent
checks=json.loads((r/'hasil-audit.json').read_text())['checks']
rows=[
('A01','Integritas data','PASS','ZIP sumber 53 fitur; DBF/CSV/JS selaras seluruh 53, 53 koordinat unik pembulatan mm.','Tidak ada baris yang hilang pada transformasi; periksa pemutakhiran dengan audit.py.','hasil-audit.json: identical_source_csv_js, source_count, unique_mm'),
('A02','Overlay batas dan anomali','PASS','46 poligon sumber digabung; 52 di dalam, 1 Estuari Dam Tukad Badung hanya 8,82 m di luar. Selatan 24, Timur 18, Utara 6, Barat 4.','Pertahankan penanda luar batas dan verifikasi koordinat/versi batas; bukan vonis kesalahan lokasi.','hasil-audit.json: outside, district_counts, source_boundary_count'),
('A03','Konsistensi raster KDE','PASS','2019 sel valid; perhitungan ulang independen dari sumber: galat maksimum 5,79×10⁻⁸ terhadap TIFF; mask beda 0 sel. JS vs TIFF: 4,99×10⁻⁷.','Pertahankan parameter dan ketelitian pembulatan; jangan hitung ulang KDE saat filter.','hasil-audit.json: kde_max_abs_error_recalc, mask_mismatch_pixels, js_max_abs_error_vs_raster'),
('A04','Sensitivitas parameter KDE','PARTIAL','h 500/1000/2000 m: puncak 4,156/1,454/0,604 DTW/km²; posisi puncak juga berubah.','Bandingkan beberapa bandwidth, pilih sesuai tujuan; h 1 km hanya eksploratif, bukan optimum.','hasil-audit.json: bandwidth_sensitivity'),
('A05','Efek tepi dan denominator','PARTIAL','Integral KDE dalam mask 38,27 pada h=1 km, dibanding 52 titik input; sekitar 26,4% massa kernel tidak tercakup mask.','Jangan pakai integral terpotong sebagai hitung DTW atau tingkat kunjungan; lakukan koreksi tepi bila perlu.','hasil-audit.json: bandwidth_sensitivity'),
('A06','Bias cakupan data','PARTIAL','Inventaris penetapan 2020, batas 2022; tidak ada kunjungan, preferensi, kapasitas, usaha informal atau deret waktu.','Tidak generalisasi ke Bali, kondisi kini, jumlah wisatawan; cek data resmi terbaru dan observasi tambahan.','data/Sumber-dan-metode-6.8.md; index.html: note'),
('A07','Asal data dan atribusi','PARTIAL','Dua ZIP asli, URL pemerintah, klaim metadata Other (Public Domain), tanggal dan catatan metode tersedia.','Empat permintaan API metadata timeout; verifikasi ulang lisensi sebelum publikasi; sumber dan tanggal harus tetap terbaca. Tidak menyatakan kepatuhan hukum.','README.md; source-metadata-check.json; hasil-audit.json: sha256'),
('A08','Privasi dan transmisi','PASS','Skema sumber titik: x, y, No, DTW, Alamat. Tidak ada kolom nama pengunjung/ID akun. Script lokal; tidak ditemukan fetch, XHR, WebSocket, beacon atau storage.','Penilaian hanya versi statis, bukan deployment. Audit lagi jika menambah autentikasi/telemetri atau data lokasi individu.','hasil-audit.json: fields, local_script_refs, network_api_tokens, storage_tokens'),
('A09','Reproduksibilitas','PARTIAL','Input asli, CSV/GPKG/TIFF, data JS, build_data.py dan checksum tersedia; audit independen KDE dapat direproduksi.','Pipeline source-to-KDE process.py berada di paket 6.8, bukan di ZIP dashboard sendiri. Catat versi dependensi dan gabungkan tautan paket.','hasil-audit.json: sha256; README.md; build_data.py'),
('A10','Interaksi dan responsif','PASS','Uji Chrome oleh koordinator: desktop 1440×1000, ponsel 390×844; filter 24/18/6/4/1, Pantai Sanur, detail outside, tidak overflow.','Bukti uji dilaporkan koordinator, bukan pengujian browser ulang oleh auditor ini. Tambah uji perangkat dan browser lainnya.','Laporan koordinator; hasil-audit.json: parent_browser_test'),
('A11','Aksesibilitas antarmuka','PARTIAL','HTML lang=id, label input, tombol peta ARIA dan keyboard Enter/Space, fokus terlihat; aria-live/role=status untuk perubahan hasil tidak ditemukan.','Tambah pengumuman jumlah/hasil untuk pembaca layar dan uji urutan fokus, kontras/target sentuh, zoom teks. Belum ada klaim WCAG.','hasil-audit.json: html_lang_id, aria_live_present, keyboard_svg_handler, visible_focus_css'),
('A12','Registrasi bukti pengujian','FAIL','QA.json lokal menyatakan browser pending, berbeda dari hasil browser koordinator yang dilaporkan PASS. Folder screenshot lokal kosong.','Perbarui QA.json dengan hasil versi/viewport, waktu dan tangkapan asli. Jangan mengarang screenshot.','hasil-audit.json: dashboard_qa_file; screenshots/'),
('A13','Klaim model AI','PASS','Tidak ada model AI/ML di kode; KDE statistik eksploratif, bukan prediksi AI; batas interpretasi ditulis pada banner.','Evaluasi fairness model, drift, akurasi prediksi tidak berlaku untuk versi ini. Jangan menyebut heatmap sebagai rekomendasi otomatis.','README.md; index.html: note, source'),
('A14','Pengujian pengguna dan deployment','PENDING','Tidak ada bukti audit screen-reader, keyboard-only lengkap, server/log, pembaruan terjadwal, atau verifikasi lapangan.','Uji dengan pengguna beragam dan pada hosting nyata sebelum klaim siap operasional.','Tidak ada artefak pengujian pada versi ZIP yang diaudit.')]
with (r/'Register-klaim.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','Aspek','Status','Bukti aktual','Tindakan/batasan','Locator bukti']);w.writerows(rows)
doc=Document();s=doc.sections[0];s.page_width=Inches(11.69);s.page_height=Inches(8.27);s.top_margin=s.bottom_margin=Inches(.45);s.left_margin=s.right_margin=Inches(.5)
st=doc.styles['Normal'];st.font.name='Times New Roman';st.font.size=Pt(11);st.font.color.rgb=RGBColor(0,0,0);st.paragraph_format.space_after=Pt(3)
def title(t):
 p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run(t).bold=True
def tab(data):
 t=doc.add_table(rows=1,cols=5);t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for c,w in zip(t.columns,[.55,1.3,1.02,3.48,4.2]):c.width=Inches(w)
 for c,v in zip(t.rows[0].cells,['ID','Aspek','Status','Bukti aktual','Tindakan / batasan']):c.text=v;c.paragraphs[0].runs[0].bold=True;c.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
 for row in data:
  cc=t.add_row().cells
  for j,(c,val) in enumerate(zip(cc,row[:5])):
   c.text=val;c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;c.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER if j in (0,1,2) else WD_ALIGN_PARAGRAPH.JUSTIFY
   for p in c.paragraphs:p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(2)
 for row in t.rows:
  pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
title('Audit bukti sistem WebGIS destinasi Denpasar — Studi kasus 15.9')
doc.add_paragraph('Ruang lingkup: dashboard 14.8, versi lokal yang mengintegrasikan inventaris DTW dan KDE 6.8. PASS = bukti memenuhi cek yang ditetapkan; PARTIAL = bukti tersedia namun terbatas; FAIL = ketidaksesuaian nyata; PENDING = belum teruji. Ini audit teknis/deskriptif, bukan sertifikasi hukum, keselamatan, atau kepatuhan aksesibilitas.')
tab(rows[:7])
doc.add_page_break();title('Audit bukti sistem WebGIS destinasi Denpasar — Lanjutan')
tab(rows[7:])
title('Bukti kuantitatif sensitivitas KDE')
doc.add_paragraph('Model Gaussian non-terkoreksi tepi dihitung ulang dari 52 lokasi dalam batas. Grid 250 m, EPSG:32750. Integral adalah penjumlahan densitas seluruh sel valid × 0,0625 km²; bukan jumlah wisatawan.')
t=doc.add_table(rows=1,cols=4);t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER
for c,v in zip(t.rows[0].cells,['Bandwidth (m)','Puncak (DTW/km²)','Lokasi puncak UTM (m)','Integral dalam mask']):c.text=v;c.paragraphs[0].runs[0].bold=True;c.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
for item in checks['bandwidth_sensitivity']:
 vals=[str(item['bandwidth_m']),f"{item['peak_dtw_km2']:.3f}".replace('.',','),f"{item['peak_easting']:.0f}; {item['peak_northing']:.0f}",f"{item['integral_inside_mask']:.2f}".replace('.',',')]
 for c,v in zip(t.add_row().cells,vals):c.text=v;c.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
p=doc.add_paragraph('Perubahan bandwidth menghasilkan perubahan puncak, lokasi puncak, dan massa di dalam batas. Hal ini bukan bukti perubahan aktual jumlah pengunjung. Pengguna harus mengetahui parameter estimasi sebelum membandingkan kawasan dan menilai kebutuhan survei lanjutan. Semua hasil numerik tersedia dalam hasil-audit.json, beserta SHA-256 berkas sumber dan kode. Register-klaim.csv mencantumkan locator bukti untuk setiap temuan.');p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
doc.save(r/'Audit Sistem GeoAI Destinasi Denpasar.docx')
print('status', {x:sum(row[2]==x for row in rows) for x in ['PASS','PARTIAL','FAIL','PENDING']})
