from pathlib import Path
import urllib.request,urllib.parse,json
import numpy as np
from osgeo import gdal
r=Path(__file__).resolve().parent;gdal.UseExceptions();gdal.SetConfigOption('GDAL_HTTP_TIMEOUT','45');gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR');gdal.SetConfigOption('CPL_VSIL_CURL_ALLOWED_EXTENSIONS','.tif')
bbox=[112.87,-8.00,113.03,-7.87]
url='https://earth-search.aws.element84.com/v1/search?'+urllib.parse.urlencode({'collections':'sentinel-2-l2a','bbox':','.join(map(str,bbox)),'datetime':'2021-07-01T00:00:00Z/2021-10-31T23:59:59Z','limit':100})
with urllib.request.urlopen(url,timeout=40) as resp:j=json.load(resp)
(r/'stac-search.json').write_text(json.dumps(j,indent=2));print('search',len(j['features']),flush=True)
candidates=sorted([s for s in j['features'] if s['properties']['proj:epsg']==32749],key=lambda s:s['properties']['eo:cloud_cover'])[:12]
rank=[]
for s in candidates:
 try:
  o=gdal.Translate('',gdal.Open('/vsicurl/'+s['assets']['scl']['href']),format='MEM',projWin=[bbox[0],bbox[3],bbox[2],bbox[1]],projWinSRS='EPSG:4326');a=o.ReadAsArray(); frac=float(np.isin(a,[4,5,6]).mean());print(s['id'],frac,flush=True);rank.append((frac,s))
  if frac>.985:break
 except Exception as e: print('candidate skipped',str(e)[:120],flush=True)
assert rank
f,s=max(rank,key=lambda z:z[0]);(r/'selected.json').write_text(json.dumps(s,indent=2));print('SELECTED',s['id'],f,flush=True)
for k in ['blue','green','red','nir','swir16','swir22','scl']:
 path=r/f'S2-{k}.tif'
 gdal.Translate(str(path),gdal.Open('/vsicurl/'+s['assets'][k]['href']),projWin=[bbox[0],bbox[3],bbox[2],bbox[1]],projWinSRS='EPSG:4326',creationOptions=['COMPRESS=DEFLATE','TILED=YES']);print(k,path.stat().st_size,flush=True)
wc='https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S09E111_Map.tif'
gdal.Translate(str(r/'WorldCover-source.tif'),gdal.Open('/vsicurl/'+wc),projWin=[bbox[0]-.005,bbox[3]+.005,bbox[2]+.005,bbox[1]-.005],projWinSRS='EPSG:4326',creationOptions=['COMPRESS=DEFLATE','TILED=YES']);print('WorldCover source downloaded',flush=True)
