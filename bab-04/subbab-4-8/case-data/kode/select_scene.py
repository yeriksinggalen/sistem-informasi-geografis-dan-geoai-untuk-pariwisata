import json,numpy as np
from pathlib import Path
from osgeo import gdal
r=Path(__file__).parent;gdal.UseExceptions();gdal.SetConfigOption('GDAL_HTTP_TIMEOUT','30');gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR')
j=json.loads((r/'stac-search.json').read_text()); rank=[]
for s in j['features']:
 if '47NMC' not in s['id']:continue
 try:
  url=s['assets']['scl']['href'];out=r/('SCL-'+s['id']+'.tif')
  d=gdal.Translate(str(out),gdal.Open('/vsicurl/'+url),projWin=[98.87,2.70,99.00,2.59],projWinSRS='EPSG:4326',creationOptions=['COMPRESS=DEFLATE','TILED=YES']);a=d.ReadAsArray();d=None;valid=float(np.isin(a,[4,5,6]).mean())
  rank.append((s['id'],valid,s['properties']['eo:cloud_cover']));print(s['id'],valid,dict(zip(*np.unique(a,return_counts=True))),flush=True)
 except Exception as e:print('failed',s['id'],str(e)[:100],flush=True)
(r/'scene-selection.json').write_text(json.dumps(sorted(rank,key=lambda x:-x[1]),indent=2));print('rank',sorted(rank,key=lambda x:-x[1]),flush=True)
