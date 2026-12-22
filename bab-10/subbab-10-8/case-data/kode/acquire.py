from pathlib import Path
from osgeo import gdal
import json,numpy as np
r=Path(__file__).parent
gdal.UseExceptions();gdal.SetConfigOption('GDAL_HTTP_TIMEOUT','30');gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR');gdal.SetConfigOption('CPL_VSIL_CURL_ALLOWED_EXTENSIONS','.tif')
box=[119.84,-8.44,119.92,-8.53]
def clip(s,k,out):
 if not out.exists():
  d=gdal.Translate(str(out),gdal.Open('/vsicurl/'+s['assets'][k]['href']),projWin=box,projWinSRS='EPSG:4326',creationOptions=['COMPRESS=DEFLATE','TILED=YES']);d=None
 return gdal.Open(str(out)).ReadAsArray()
for year in [2020,2025]:
 j=json.loads((r/f'stac-{year}.json').read_text());rank=[]
 for s in sorted(j['features'],key=lambda x:x['properties']['eo:cloud_cover'])[:6]:
  try:
   a=clip(s,'scl',r/(s['id']+'-SCL.tif'));frac=float(np.isin(a,[4,5,6]).mean());land=float(np.isin(a,[4,5]).mean())
   rank.append({'id':s['id'],'valid':frac,'land':land,'tile_cloud':s['properties']['eo:cloud_cover']})
   print(year,s['id'],frac,land,flush=True)
  except Exception as e:print('error',s['id'],str(e),flush=True)
 (r/f'QC-candidates-{year}.json').write_text(json.dumps(rank,indent=2))
 # Maximum local valid SCL fraction among first 6 by tile cloud.
 winner=max(rank,key=lambda x:x['valid'])
 s=next(x for x in j['features'] if x['id']==winner['id'])
 (r/f'selected-{year}.json').write_text(json.dumps(s,indent=2))
 for k in ['red','green','blue','nir','scl']:
  target=r/f'{year}-{k}.tif';clip(s,k,target);print(target.name,target.stat().st_size,flush=True)
