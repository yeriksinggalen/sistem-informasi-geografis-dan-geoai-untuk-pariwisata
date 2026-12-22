"""Unduh batas kabupaten/kota se-Indonesia yang digeneralisasi (+-300 m) untuk diagram lokasi."""
import datetime, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unduh_rbi import get, BW
U = BW + "/BATAS_KABKOTA_AR/MapServer/0"
out, ogr = sys.argv[1], sys.argv[2]
if os.path.exists(out): sys.exit("sudah ada; tidak ditimpa")
d = get(U + "/query", where="1=1", returnIdsOnly="true", f="json"); ids = sorted(d["objectIds"]); F = []
for i in range(0, len(ids), 20):
    F += get(U + "/query", objectIds=",".join(map(str, ids[i:i + 20])), outFields="WADMKK,WADMPR", outSR=4326,
             maxAllowableOffset=0.003, geometryPrecision=5, f="geojson")["features"]
    print(len(F), "/", len(ids), flush=True)
assert len(F) == len(ids)
with tempfile.TemporaryDirectory() as t:
    j = os.path.join(t, "k.geojson"); json.dump({"type": "FeatureCollection", "features": [x for x in F if x.get("geometry")]}, open(j, "w"))
    subprocess.run([ogr, "-f", "GPKG", out, j, "-nln", "kabkota", "-nlt", "PROMOTE_TO_MULTI", "-makevalid"], check=True)
json.dump({"penyedia": "Badan Informasi Geospasial (BIG)", "url": U, "generalisasi_derajat": 0.003, "fitur": len(F),
           "tanggal_akses": datetime.date.today().isoformat()}, open(os.path.splitext(out)[0] + "-sumber.json", "w"), indent=2)
