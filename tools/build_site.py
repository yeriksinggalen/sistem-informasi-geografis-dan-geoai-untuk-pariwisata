#!/usr/bin/env python3
"""Menyusun halaman situs pendamping buku dari berkas JSON di folder assets/.

Sumber isi:
  assets/outline.json    judul bab dan subbab, kelompok, dan deskripsi bab
  assets/ringkasan.json  pokok bahasan setiap subbab konsep
  assets/bagan.json      bagan setiap subbab konsep dan subbab 15.9
  assets/kasus.json      pengantar, gambar, tabel, dan batasan setiap studi kasus
  assets/resources.json  tautan hasil, data, kode, dan referensi setiap subbab

Jalankan dari mana saja: python3 tools/build_site.py
Tambahkan --periksa untuk memeriksa sumber tanpa menulis berkas.
Hanya memakai pustaka bawaan Python 3.9 atau yang lebih baru.
"""
import json
import re
import struct
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

AKAR = Path(__file__).resolve().parent.parent
REPO = "https://github.com/yeriksinggalen/sistem-informasi-geografis-dan-geoai-untuk-pariwisata"
SITUS = "GeoAI Pariwisata"
SUMBER_BAGAN = "Sumber: Sintesis hasil telaah literatur, dielaborasi oleh penulis."
DESKRIPSI = "Portal pendamping buku Sistem Informasi Geografis dan GeoAI untuk Pariwisata"
KARTU = {
    "hasil": ("Hasil dan visualisasi", "Keluaran analisis yang dapat dibuka atau diunduh."),
    "data": ("Data dan metadata", "Data olahan, metadata, sumber asli, dan lisensi."),
    "kode": ("Kode", "Skrip untuk menelusuri dan mengulang analisis."),
}


def baca(nama):
    return json.loads((AKAR / "assets" / nama).read_text(encoding="utf-8"))


OUTLINE = baca("outline.json")
RINGKASAN = baca("ringkasan.json")
BAGAN = baca("bagan.json")
KASUS = baca("kasus.json")
RESOURCES = baca("resources.json")["subchapters"]


def e(teks):
    return escape(str(teks), quote=True)


def nomor_bab(bab):
    return bab["slug"].split("-")[1]


def jenis(sub):
    if sub["number"] in KASUS:
        return "kasus"
    judul = sub["title"].lower()
    return judul if judul in ("pendahuluan", "penutup") else "konsep"


def judul_kasus(sub):
    judul = sub["title"].split(" - ", 1)[-1]
    return judul[0].upper() + judul[1:]


def kasus_bab(bab):
    return next(s for s in bab["sub"] if jenis(s) == "kasus")


def referensi(bab, sub):
    return RESOURCES.get(f"{bab['slug']}/{sub['slug']}", {}).get("referensi", [])


def alamat(url, naik):
    """Mengubah alamat di resources.json (relatif terhadap assets/) menjadi href."""
    if re.match(r"https?://", url):
        return url
    jalur = url.removeprefix("../")
    if jalur.endswith(".md"):
        return f"{REPO}/blob/main/{quote(jalur)}"
    return naik + quote(jalur)


def kerangka(judul, naik, isi):
    return (
        '<!doctype html><html lang="id"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="description" content="{DESKRIPSI}"><meta name="theme-color" content="#123b37">'
        f'<title>{e(judul)} | {SITUS}</title><link rel="stylesheet" href="{naik}assets/site.css">'
        f'<script defer src="{naik}assets/site.js"></script></head><body>'
        '<a class="skip" href="#main">Lewati ke konten</a><header class="bar"><div class="wrap nav">'
        f'<a class="brand" href="{naik}index.html"><span class="brand-icon">◎</span>'
        '<span>GEOAI<span class="brand-small">ATLAS PARIWISATA</span></span></a>'
        f'<nav aria-label="Navigasi utama"><a href="{naik}index.html#bab">Bab</a>'
        f'<a href="{naik}index.html#kasus">Studi kasus</a><a href="{naik}index.html#data">Data &amp; software</a>'
        f'<a class="repo" href="{REPO}">GitHub ↗</a></nav></div></header>\n'
        f'<main id="main">{isi}</main>\n'
        '<footer><div class="wrap footer-inner"><div><strong>GeoAI · Atlas Pariwisata</strong>'
        '<p>Portal pendamping buku referensi oleh Dr. Yerik Afrianto Singgalen, M.Si., M.Kom.</p></div>'
        f'<div><a href="{REPO}">Repositori GitHub ↗</a><p>Ilustrasi konseptual dibuat dengan AI; '
        'hasil analisis disertakan sebagai bukti yang terverifikasi.</p></div></div></footer></body></html>\n'
    )


# ---------------------------------------------------------------- subbab

def daftar_tautan(entri, naik):
    butir = []
    for x in entri:
        catatan = f'<p>{e(x["note"])}</p>' if x.get("note") else ""
        butir.append(f'<li><a href="{e(alamat(x["url"], naik))}">{e(x["title"])}</a>{catatan}</li>')
    return f'<div class="resource-list"><ul>{"".join(butir)}</ul></div>'


def bagian_referensi(bab, sub):
    daftar = referensi(bab, sub)
    if not daftar:
        return ""
    butir = "".join(
        f'<li>{e(x["title"])} <a href="{e(x["url"])}">{e(x["url"])}</a></li>' for x in daftar
    )
    return (
        '<section class="block"><h2>Referensi ilmiah</h2>'
        f'<p>{len(daftar)} artikel yang ditelaah untuk subbab ini. '
        "Teks lengkap tersedia di penerbit melalui tautan DOI.</p>"
        f'<ol class="ref-list">{butir}</ol></section>'
    )


def baris_subbab(bab, sub, awalan):
    macam = jenis(sub)
    keterangan = "Studi kasus Indonesia" if macam == "kasus" else "Materi pendamping"
    return (
        f'<a class="sub-row" href="{awalan}{sub["slug"]}/"><span class="sub-index">{sub["number"]}</span>'
        f'<span><strong>{e(sub["title"])}</strong><small>{keterangan}</small></span>'
        f'<span class="small-tag">{e(label(bab, sub))}</span><span class="arrow">↗</span></a>'
    )


def label(bab, sub):
    macam = jenis(sub)
    if macam == "kasus":
        return KASUS[sub["number"]]["status"]
    if macam == "konsep":
        return f"{len(referensi(bab, sub))} referensi"
    return "Pengantar bab" if macam == "pendahuluan" else "Rangkuman tautan"


def kartu_kasus(bab, teks):
    k = kasus_bab(bab)
    return (
        f'<div class="notice"><strong>Studi kasus bab ini: {k["number"]} {e(judul_kasus(k))}</strong>'
        f'<p>{teks}</p><a href="../{k["slug"]}/">Buka studi kasus {k["number"]} →</a></div>'
    )


def isi_konsep(bab, sub):
    return (
        f'<p class="lead-text">{e(RINGKASAN[sub["number"]])}</p>'
        + figur_bagan(bab, sub)
        + kartu_kasus(
            bab,
            "Subbab ini membahas konsep, sehingga tidak memiliki data atau kode tersendiri. "
            "Penerapannya dapat dilihat pada studi kasus bab.",
        )
        + bagian_referensi(bab, sub)
    )


def isi_pendahuluan(bab, sub):
    baris = "".join(baris_subbab(bab, s, "../") for s in bab["sub"] if s is not sub)
    return (
        f'<p class="lead-text">{e(bab["description"])} Bab ini terdiri atas {len(bab["sub"])} subbab, '
        "dari pengantar sampai penutup, dengan satu studi kasus di Indonesia.</p>"
        f'<section class="block"><h2>Isi bab</h2><div class="sub-list">{baris}</div></section>'
    )


def isi_penutup(bab, sub):
    k = kasus_bab(bab)
    info = KASUS[k["number"]]
    konsep = "".join(baris_subbab(bab, s, "../") for s in bab["sub"] if jenis(s) == "konsep")
    return (
        '<p class="lead-text">Halaman ini mengumpulkan tautan untuk meninjau kembali isi bab '
        "beserta hasil studi kasusnya.</p>"
        f'<div class="notice"><strong>Studi kasus {k["number"]}: {e(judul_kasus(k))}</strong>'
        f'<p>{e(info["intro"])}</p><p>{e(info["batasan"])}</p>'
        f'<a href="../{k["slug"]}/">Lihat hasil lengkap →</a></div>'
        f'<section class="block"><h2>Konsep yang dibahas</h2><div class="sub-list">{konsep}</div></section>'
    )


def figur(g):
    berkas = "case-data/" + quote(g["berkas"])
    tujuan = "case-data/" + quote(g.get("tautan", g["berkas"]))
    return (
        f'<figure class="result-figure"><a href="{tujuan}"><img src="{berkas}" alt="{e(g["alt"])}"></a>'
        f'<figcaption>{e(g["keterangan"])}</figcaption></figure>'
    )


def ukuran_png(berkas):
    with open(berkas, "rb") as f:
        return struct.unpack(">II", f.read(24)[16:])


def figur_bagan(bab, sub):
    g = BAGAN.get(sub["number"])
    if not g:
        return ""
    # Bagan ditampilkan dua pertiga ukuran aslinya agar besar teksnya seragam.
    lebar, tinggi = (round(x * 2 / 3) for x in ukuran_png(AKAR / bab["slug"] / sub["slug"] / g["berkas"]))
    berkas = quote(g["berkas"])
    return (
        f'<figure class="result-figure diagram"><a href="{berkas}"><img src="{berkas}" '
        f'width="{lebar}" height="{tinggi}" style="width:{lebar}px" alt="{e(g["alt"])}"></a>'
        f'<figcaption>{e(g["keterangan"])}. {SUMBER_BAGAN}</figcaption></figure>'
    )


def tabel_html(t):
    kepala = "".join(f'<th scope="col">{e(x)}</th>' for x in t["kolom"])
    baris = "".join(
        f'<tr><th scope="row">{e(b[0])}</th>' + "".join(f"<td>{e(x)}</td>" for x in b[1:]) + "</tr>"
        for b in t["baris"]
    )
    return (
        f'<div class="table-scroll" tabindex="0" role="region" aria-label="{e(t["judul"])}">'
        f'<table class="result-table"><caption>{e(t["judul"])}</caption>'
        f"<thead><tr>{kepala}</tr></thead><tbody>{baris}</tbody></table></div>"
    )


def bagian_hasil(info):
    return (
        f'<section class="block"><h2>Hasil utama</h2>{tabel_html(info["tabel"])}'
        f'<p class="limit"><strong>Batasan.</strong> {e(info["batasan"])}</p></section>'
    )


def bagian_gee(info):
    if "gee" not in info:
        return ""
    return (
        f'<section class="block"><h2>Pemeriksaan silang di Google Earth Engine</h2><p>{e(info["gee"]["teks"])}</p>'
        f'{tabel_html(info["gee"]["tabel"])}{figur(info["gee"]["gambar"])}</section>'
    )


def isi_kasus(bab, sub, naik):
    info = KASUS[sub["number"]]
    sumber = RESOURCES[f"{bab['slug']}/{sub['slug']}"]
    kartu = "".join(
        f'<article class="resource-card"><h3>{judul}</h3><p>{ket}</p>{daftar_tautan(sumber[kunci], naik)}</article>'
        for kunci, (judul, ket) in KARTU.items()
        if sumber[kunci]
    )
    aksi = ""
    if "aksi" in info:
        aksi = f'<p><a class="btn solid" href="case-data/{info["aksi"]["url"]}">{e(info["aksi"]["teks"])}</a></p>'
    return (
        f'<p class="lead-text">{e(info["intro"])}</p>{aksi}{figur_bagan(bab, sub)}{"".join(map(figur, info["gambar"]))}'
        f'{bagian_hasil(info)}{bagian_gee(info)}'
        f'<section class="block"><h2>Berkas</h2><div class="resource-grid">{kartu}</div></section>'
        + bagian_referensi(bab, sub)
        + '<div class="notice"><strong>Tentang gambar</strong><p>Gambar di bagian atas halaman adalah ilustrasi '
        "konseptual, bukan hasil analisis maupun foto lokasi sebenarnya.</p>"
        f'<a href="{REPO}/tree/main/{bab["slug"]}/{sub["slug"]}">Lihat folder sumber di GitHub ↗</a></div>'
    )


def halaman_subbab(bab, sub):
    naik, macam, n = "../../", jenis(sub), nomor_bab(bab)
    i = bab["sub"].index(sub)
    isi = {
        "konsep": lambda: isi_konsep(bab, sub),
        "pendahuluan": lambda: isi_pendahuluan(bab, sub),
        "penutup": lambda: isi_penutup(bab, sub),
        "kasus": lambda: isi_kasus(bab, sub, naik),
    }[macam]()
    if macam == "kasus":
        jenis_teks, status, kepala = "STUDI KASUS INDONESIA", KASUS[sub["number"]]["status"], "Ringkasan studi kasus"
    else:
        jenis_teks, status = "MATERI PENDAMPING", "Materi pendamping tersedia"
        kepala = {"konsep": "Pokok bahasan", "pendahuluan": "Gambaran bab", "penutup": "Tinjauan bab"}[macam]
    if i + 1 < len(bab["sub"]):
        lanjut = f'<a href="../{bab["sub"][i + 1]["slug"]}/">Subbab berikutnya →</a>'
    elif bab is not OUTLINE[-1]:
        berikut = OUTLINE[OUTLINE.index(bab) + 1]
        lanjut = f'<a href="../../{berikut["slug"]}/">Bab berikutnya →</a>'
    else:
        lanjut = f'<a href="{naik}index.html#bab">Semua bab →</a>'
    utama = (
        '<section class="inner-hero"><div class="wrap"><div class="breadcrumbs">'
        f'<a href="{naik}index.html">Beranda</a> / <a href="../">Bab {n}</a> / {sub["number"]}</div>'
        f'<div class="inner-grid"><div><span class="eyebrow light">{jenis_teks} · {sub["number"]}</span>'
        f'<h1>{e(sub["title"])}</h1><p>{e(bab["title"])}</p><span class="status">● {e(status)}</span></div>'
        f'<img src="{naik}assets/images/{n}.webp" alt="Ilustrasi konseptual bab {n}"></div></div></section>\n'
        f'<section class="wrap section"><div class="section-head"><h2>{kepala}</h2>'
        '<button class="copy-button" id="copy-link">Salin tautan halaman</button></div>'
        f'{isi}<div class="paging"><a href="../">← Kembali ke Bab {n}</a>{lanjut}</div></section>'
    )
    return kerangka(f'{sub["number"]} {sub["title"]}', naik, utama)


def tabel_md(t):
    baris = ["| " + " | ".join(x) + " |" for x in [t["kolom"], *t["baris"]]]
    baris.insert(1, "|" + " --- |" * len(t["kolom"]))
    return [t["judul"] + ":", "", *baris, ""]


def readme_subbab(bab, sub):
    macam = jenis(sub)
    b = [f'# {sub["number"]} {sub["title"]}', "", f'Bab {nomor_bab(bab)}: {bab["title"]}', ""]
    g = BAGAN.get(sub["number"])
    bagan = [f'![{g["alt"]}]({quote(g["berkas"])})', "", f'{g["keterangan"]}. {SUMBER_BAGAN}', ""] if g else []
    if macam == "kasus":
        info, sumber = KASUS[sub["number"]], RESOURCES[f"{bab['slug']}/{sub['slug']}"]
        b += [info["intro"], "", *bagan, "## Hasil utama", "", *tabel_md(info["tabel"]), "Batasan: " + info["batasan"], ""]
        if "gee" in info:
            b += ["## Pemeriksaan silang di Google Earth Engine", "", info["gee"]["teks"], ""]
            b += tabel_md(info["gee"]["tabel"])
        for kunci, (judul, _) in KARTU.items():
            if not sumber[kunci]:
                continue
            b += [f"## {judul}", ""]
            for x in sumber[kunci]:
                url = x["url"]
                if not re.match(r"https?://", url):
                    url = quote(url.removeprefix(f"../{bab['slug']}/{sub['slug']}/"))
                    if url.startswith("../"):  # berkas di luar folder subbab, mis. skrip-peta/
                        url = "../" + url
                b.append(f'- [{x["title"]}]({url})' + (f'. {x["note"]}' if x.get("note") else ""))
            b.append("")
    else:
        k = kasus_bab(bab)
        b += [RINGKASAN[sub["number"]] if macam == "konsep" else bab["description"], "", *bagan]
        b += [f'Studi kasus bab ini: [{k["number"]} {judul_kasus(k)}](../{k["slug"]}/)', ""]
    if referensi(bab, sub):
        b += ["## Referensi ilmiah", ""]
        b += [f'- {x["title"]} <{x["url"]}>' for x in referensi(bab, sub)]
        b += ["", "Teks lengkap artikel tidak disertakan di repositori ini."]
    return "\n".join(b).rstrip() + "\n"


# ---------------------------------------------------------------- bab dan beranda

def halaman_bab(bab):
    i, n = OUTLINE.index(bab), nomor_bab(bab)
    if i + 1 < len(OUTLINE):
        lanjut = f'<a href="../{OUTLINE[i + 1]["slug"]}/">Bab berikutnya →</a>'
    else:
        lanjut = '<a href="../index.html#kasus">Lihat studi kasus →</a>'
    utama = (
        '<section class="inner-hero"><div class="wrap"><div class="breadcrumbs"><a href="../index.html">Beranda</a> '
        f'/ Bab {n}</div><div class="inner-grid"><div><span class="eyebrow light">BAB {n} · {e(bab["group"])}</span>'
        f'<h1>{e(bab["title"])}</h1><p>{e(bab["description"])}</p>'
        '<span class="image-label inline">Ilustrasi konseptual, bukan hasil analisis</span></div>'
        f'<img src="../assets/images/{n}.webp" alt="Ilustrasi konseptual {e(bab["title"])}"></div></div></section>\n'
        f'<section class="wrap section"><span class="eyebrow">STRUKTUR BAB</span><h2>{len(bab["sub"])} subbab</h2>'
        "<p>Setiap subbab mempunyai tautan permanen yang dapat dituju melalui QR code di buku.</p>"
        f'<div class="sub-list">{"".join(baris_subbab(bab, s, "") for s in bab["sub"])}</div>'
        f'<div class="paging"><a href="../index.html#bab">← Semua bab</a>{lanjut}</div></section>'
    )
    return kerangka(bab["title"], "../", utama)


def readme_bab(bab):
    baris = [f'- [{s["number"]} {s["title"]}]({s["slug"]}/)' for s in bab["sub"]]
    return f'# Bab {nomor_bab(bab)}: {bab["title"]}\n\n{bab["description"]}\n\n' + "\n".join(baris) + "\n"


def kartu_bab(bab):
    n = nomor_bab(bab)
    saring = " ".join([bab["title"], bab["group"], *(s["title"] for s in bab["sub"])]).lower()
    return (
        f'<article class="chapter-card" data-filter="{e(saring)}" data-group="{e(bab["group"])}">'
        f'<a class="card-link" href="{bab["slug"]}/"><div class="card-image"><img src="assets/images/{n}.webp" '
        f'alt="Ilustrasi konseptual {e(bab["title"])}" loading="lazy"><span class="card-num">BAB {n}</span></div>'
        f'<div class="card-content"><span class="eyebrow">{e(bab["group"])}</span><h3>{e(bab["title"])}</h3>'
        f'<p>{e(bab["description"])}</p><div class="card-meta"><span>{len(bab["sub"])} subbab</span>'
        "<span>Jelajahi bab <b>↗</b></span></div></div></a></article>"
    )


def kartu_beranda_kasus(bab):
    n, k = nomor_bab(bab), kasus_bab(bab)
    return (
        f'<a class="case-card" href="{bab["slug"]}/{k["slug"]}/"><img src="assets/images/{n}.webp" alt="" '
        f'loading="lazy"><div><span class="eyebrow">BAB {n} · {k["number"]}</span><h3>{e(judul_kasus(k))}</h3>'
        f'<span class="small-tag">{e(KASUS[k["number"]]["status"])}</span></div><span class="arrow">↗</span></a>'
    )


def isi_penanda(teks, nama, isi):
    pola = re.compile(rf"(<!-- {nama}:mulai -->).*?(<!-- {nama}:selesai -->)", re.S)
    if len(pola.findall(teks)) != 1:
        raise SystemExit(f"Penanda {nama} tidak ditemukan tepat satu kali di index.html")
    return pola.sub(lambda m: m.group(1) + isi + m.group(2), teks)


def beranda():
    teks = (AKAR / "index.html").read_text(encoding="utf-8")
    teks = isi_penanda(teks, "daftar-bab", "".join(map(kartu_bab, OUTLINE)))
    return isi_penanda(teks, "daftar-kasus", "".join(map(kartu_beranda_kasus, OUTLINE)))


# ---------------------------------------------------------------- pemeriksaan

def periksa():
    galat, konsep, kasus = [], set(), set()
    for bab in OUTLINE:
        for sub in bab["sub"]:
            macam, kunci = jenis(sub), f"{bab['slug']}/{sub['slug']}"
            if macam == "konsep":
                konsep.add(sub["number"])
            if macam == "kasus":
                kasus.add(sub["number"])
                info = KASUS[sub["number"]]
                gee = [info["gee"]] if "gee" in info else []
                for g in info["gambar"] + [x["gambar"] for x in gee]:
                    for nama in (g["berkas"], g.get("tautan", g["berkas"])):
                        if not (AKAR / kunci / "case-data" / nama).is_file():
                            galat.append(f"{kunci}: berkas {nama} tidak ada")
                for t in [info["tabel"]] + [x["tabel"] for x in gee]:
                    if any(len(b) != len(t["kolom"]) for b in t["baris"]):
                        galat.append(f"{kunci}: jumlah kolom tabel tidak sama")
            g = BAGAN.get(sub["number"])
            if g and not (AKAR / kunci / g["berkas"]).is_file():
                galat.append(f"{kunci}: berkas {g['berkas']} tidak ada")
            if macam in ("konsep", "kasus") and not referensi(bab, sub):
                galat.append(f"{kunci}: referensi kosong")
            for grup in RESOURCES.get(kunci, {}).values():
                for x in grup:
                    lokal = not re.match(r"https?://", x["url"])
                    if lokal and not (AKAR / "assets" / x["url"]).resolve().is_file():
                        galat.append(f"{kunci}: {x['url']} tidak ada")
    if konsep != set(RINGKASAN):
        galat.append(f"ringkasan.json tidak cocok: {sorted(konsep ^ set(RINGKASAN))}")
    if not konsep <= set(BAGAN) <= konsep | kasus:
        galat.append(f"bagan.json tidak cocok: {sorted((konsep - set(BAGAN)) | (set(BAGAN) - konsep - kasus))}")
    if kasus != set(KASUS):
        galat.append(f"kasus.json tidak cocok: {sorted(kasus ^ set(KASUS))}")
    return galat


def utama():
    galat = periksa()
    if galat:
        raise SystemExit("\n".join(galat))
    if "--periksa" in sys.argv:
        print("Sumber situs lengkap.")
        return
    keluaran = {AKAR / "index.html": beranda()}
    for bab in OUTLINE:
        folder = AKAR / bab["slug"]
        keluaran[folder / "index.html"] = halaman_bab(bab)
        keluaran[folder / "README.md"] = readme_bab(bab)
        for sub in bab["sub"]:
            keluaran[folder / sub["slug"] / "index.html"] = halaman_subbab(bab, sub)
            keluaran[folder / sub["slug"] / "README.md"] = readme_subbab(bab, sub)
    for berkas, teks in keluaran.items():
        berkas.write_text(teks, encoding="utf-8")
    print(f"{len(keluaran)} berkas ditulis.")


if __name__ == "__main__":
    utama()
