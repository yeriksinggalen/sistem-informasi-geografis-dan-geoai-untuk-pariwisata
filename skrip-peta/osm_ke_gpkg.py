"""Ubah hasil Overpass API (JSON, `out geom`) menjadi GeoPackage peta dasar.

Pakai: python osm_ke_gpkg.py <overpass.json> <keluaran.gpkg>
Data (c) kontributor OpenStreetMap, ODbL 1.0. Kelas jalan OSM disetarakan dengan kelas
penyajian peta dasar (kolom REMARK) agar memakai simbol yang sama dengan data RBI.
"""
import json, os, sys
from osgeo import gdal, ogr, osr
gdal.UseExceptions()
gdal.SetConfigOption("OGR_SQLITE_JOURNAL", "DELETE")
JALAN = {"trunk": "Jalan Arteri", "primary": "Jalan Arteri", "secondary": "Jalan Kolektor", "tertiary": "Jalan Kolektor",
         "residential": "Jalan Lokal", "unclassified": "Jalan Lokal", "living_street": "Jalan Lain", "service": "Jalan Lain",
         "track": "Jalan Lain", "footway": "Jalan Setapak", "path": "Jalan Setapak", "pedestrian": "Jalan Setapak",
         "cycleway": "Jalan Setapak", "steps": "Jalan Setapak"}
masuk, keluar = sys.argv[1:3]
if os.path.exists(keluar): sys.exit(f"{keluar} sudah ada; tidak ditimpa")
d = json.load(open(masuk)); srs = osr.SpatialReference(); srs.ImportFromEPSG(4326); srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
ds = ogr.GetDriverByName("GPKG").CreateDataSource(keluar); L = {}
ds.StartTransaction()
def lay(n, t):
    if n not in L:
        l = ds.CreateLayer(n, srs, t, ["FID=gid"])
        for k in ("NAMOBJ", "REMARK", "osm_tag"): l.CreateField(ogr.FieldDefn(k, ogr.OFTString))
        L[n] = l
    return L[n]
def tulis(n, t, g, nama, rem, tag):
    l = lay(n, t); f = ogr.Feature(l.GetLayerDefn()); f["NAMOBJ"], f["REMARK"], f["osm_tag"] = nama, rem, tag; f.SetGeometry(g); l.CreateFeature(f)
for e in d["elements"]:
    t = e["tags"]; nama = t.get("name")
    if e["type"] == "node":
        g = ogr.Geometry(ogr.wkbPoint); g.AddPoint_2D(e["lon"], e["lat"])
        k = next((k for k in ("place", "natural") if k in t), None)
        if k: tulis("tempat", ogr.wkbPoint, g, nama, t[k], k)
        continue
    p = [(q["lon"], q["lat"]) for q in e["geometry"] if q]
    g = ogr.Geometry(ogr.wkbLineString)
    for a in p: g.AddPoint_2D(*a)
    def luas():
        r = ogr.Geometry(ogr.wkbLinearRing)
        for a in p: r.AddPoint_2D(*a)
        b = ogr.Geometry(ogr.wkbPolygon); b.AddGeometry(r); return b
    tutup = len(p) > 3 and p[0] == p[-1]
    if t.get("highway") in JALAN: tulis("jalan", ogr.wkbLineString, g, nama, JALAN[t["highway"]], t["highway"])
    elif t.get("railway") == "rail": tulis("kereta", ogr.wkbLineString, g, nama, "Rel", t.get("service") or "utama")
    elif "building" in t and tutup: tulis("bangunan", ogr.wkbPolygon, luas(), nama, t["building"], "building")
    elif t.get("natural") == "water" and tutup: tulis("air_area", ogr.wkbPolygon, luas(), nama, t.get("water") or "", "water")
    elif t.get("waterway") in ("river", "stream", "canal", "drain", "ditch"): tulis("sungai_garis", ogr.wkbLineString, g, nama, t["waterway"], "waterway")
    elif t.get("aeroway") == "runway": tulis("landasan", ogr.wkbLineString, g, nama, "runway", "aeroway")
ds.CommitTransaction()
for n, l in L.items(): print(n, l.GetFeatureCount())
json.dump({"penyedia": "OpenStreetMap melalui Overpass API", "lisensi": "ODbL 1.0, (c) kontributor OpenStreetMap",
           "data_per": d["osm3s"]["timestamp_osm_base"]}, open(os.path.splitext(keluar)[0] + "-sumber.json", "w"), indent=2)
