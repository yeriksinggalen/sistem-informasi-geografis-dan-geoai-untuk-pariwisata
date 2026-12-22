"""Unduh data dasar RBI (BIG) per studi kasus ke satu GeoPackage.

Pakai: python3 unduh_rbi.py <keluaran.gpkg> <xmin,ymin,xmax,ymax WGS84> [--ogr2ogr PATH]
Setiap layer dicatat (URL, nomor layer, skala, jumlah fitur, tanggal akses) pada
berkas JSON berdampingan. Data (c) Badan Informasi Geospasial; GPKG tidak disebarluaskan.
"""
import argparse, datetime, json, os, subprocess, sys, tempfile
RBI = "https://geoservices.big.go.id/rbi/rest/services/BASEMAP/Rupabumi_Indonesia/MapServer"
BW = "https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH"
# nama layer keluaran: (layanan, id, keterangan)
LAYERS = {
    "jalan": (RBI, 547, "Ruas Jalan 1:25.000"), "kereta": (RBI, 548, "Jalur Kereta Api 1:25.000"),
    "sungai_garis": (RBI, 566, "Sungai (garis) 1:25.000"), "sungai_area": (RBI, 598, "Sungai (area) 1:25.000"),
    "garis_pantai": (RBI, 563, "Garis Pantai 1:25.000"), "danau": (RBI, 594, "Danau 1:25.000"),
    "empang": (RBI, 595, "Empang 1:25.000"),
    "permukiman": (RBI, 583, "Permukiman (area) 1:25.000"), "toponim": (RBI, 7, "Toponim 25K"),
    "toponim_pulau": (RBI, 8, "Toponim Pulau 25K"), "cagar_budaya": (RBI, 446, "Situs Cagar Budaya (titik) 1:25.000"),
    "area_kec": (BW + "/BATAS_KECAMATAN_AR/MapServer", 0, "Area Kecamatan, edisi Juni 2026"),
    "area_desa": (BW + "/BATAS_DESAKEL_AR/MapServer", 0, "Area Desa/Kelurahan, edisi Juni 2026 (sebagian indikatif)"),
    "batas": (BW + "/BATAS_KABKOTA_LN/MapServer", 0, "Garis batas wilayah administrasi, edisi Juni 2026 (sebagian indikatif)"),
}
# lokasi yang belum memiliki RBI 1:25.000: gunakan --skala 50
LAYERS_50 = {
    "jalan": (RBI, 660, "Ruas Jalan 1:50.000"), "sungai_garis": (RBI, 673, "Sungai (garis) 1:50.000"),
    "danau": (RBI, 702, "Danau 1:50.000"), "permukiman": (RBI, 688, "Permukiman (area) 1:50.000"),
    "toponim": (RBI, 9, "Toponim 50K"), **{k: LAYERS[k] for k in ("area_kec", "area_desa", "batas")},
}
# skala regional (dua kabupaten): RBI 1:25.000 yang disaring agar sesuai skala 1:250.000
BERNAMA = "NAMOBJ IS NOT NULL AND NAMOBJ<>' ' AND NAMOBJ<>''"
LAYERS_REG = {
    "jalan": (RBI, 547, "Ruas Jalan 1:25.000, arteri dan kolektor", "REMARK IN ('Jalan Arteri','Jalan Kolektor')"),
    "kereta": LAYERS["kereta"], "sungai_garis": (RBI, 566, "Sungai (garis) 1:25.000, yang bernama", BERNAMA),
    **{k: LAYERS[k] for k in ("sungai_area", "garis_pantai")},
    "toponim": (RBI, 7, "Toponim 25K, unsur laut dan ibu kota", "REMARK IN ('Teluk','Tanjung','Ujung','Ibukota Kecamatan','Kota','Kecamatan','Gunung')"),
    "area_kec": LAYERS["area_kec"], "batas": (*LAYERS["batas"], "KLBADM IN (1,2,3)"),
}
def get(url, **p):
    a = ["curl", "-sS", "-m", "240", "--retry", "4", "-G", url]
    for k, v in p.items(): a += ["--data-urlencode", f"{k}={v}"]
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr)
    d = json.loads(r.stdout)
    if "error" in d: raise RuntimeError(f"{url}: {d['error']}")
    return d
def fetch(service, lid, bbox, where="1=1", **extra):
    base = dict(where=where, geometry=bbox, geometryType="esriGeometryEnvelope", inSR=4326,
                spatialRel="esriSpatialRelIntersects")
    url = f"{service}/{lid}/query"
    ids = get(url, returnIdsOnly="true", f="json", **base)
    oid, ids = ids["objectIdFieldName"], sorted(ids.get("objectIds") or [])
    n, feats = len(ids), []
    for i in range(0, n, 200):  # minta per ID agar tidak ada fitur ganda/terlewat
        d = get(url, objectIds=",".join(map(str, ids[i:i + 200])), outFields="*", outSR=4326, f="geojson", **extra)
        feats += d["features"]
    if len(feats) != n: raise RuntimeError(f"layer {lid}: {len(feats)} dari {n} fitur")
    return feats
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("bbox"); ap.add_argument("--ogr2ogr", default="ogr2ogr"); ap.add_argument("--skala", default="25", choices=("25", "50", "reg"))
    a = ap.parse_args()
    if os.path.exists(a.out): sys.exit(f"{a.out} sudah ada; tidak ditimpa")
    log = {"penyedia": "Badan Informasi Geospasial (BIG)", "tanggal_akses": datetime.date.today().isoformat(), "bbox_wgs84": a.bbox, "layer": []}
    with tempfile.TemporaryDirectory() as t:
        for name, (svc, lid, ket, *syarat) in {"25": LAYERS, "50": LAYERS_50, "reg": LAYERS_REG}[a.skala].items():
            f = [x for x in fetch(svc, lid, a.bbox, *syarat) if x.get("geometry")]
            log["layer"].append(dict(nama=name, keterangan=ket, url=f"{svc}/{lid}", fitur=len(f)))
            print(name, len(f), flush=True)
            if not f: continue
            j = os.path.join(t, name + ".geojson"); json.dump({"type": "FeatureCollection", "features": f}, open(j, "w"))
            subprocess.run([a.ogr2ogr, "-f", "GPKG", "-update", "-append", a.out, j, "-nln", name, "-nlt", "PROMOTE_TO_MULTI",
                            "-dim", "XY", "-lco", "FID=gid"] if os.path.exists(a.out) else
                           [a.ogr2ogr, "-f", "GPKG", a.out, j, "-nln", name, "-nlt", "PROMOTE_TO_MULTI", "-dim", "XY", "-lco", "FID=gid"], check=True)
    json.dump(log, open(os.path.splitext(a.out)[0] + "-sumber.json", "w"), indent=2, ensure_ascii=False)
if __name__ == "__main__": main()
