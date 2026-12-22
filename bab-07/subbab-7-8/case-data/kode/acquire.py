from pathlib import Path
from osgeo import gdal
import json,numpy as np
r=Path(__file__).parent;gdal.UseExceptions();gdal.SetConfigOption('GDAL_HTTP_TIMEOUT','30');gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR');gdal.SetConfigOption('CPL_VSIL_CURL_ALLOWED_EXTENSIONS','.tif')
box=[112.84,-7.53,112.94,-7.62];pairs={2020:['S2A_49MGM_20200917_1_L2A','S2A_49MGM_20200917_2_L2A'],2025:['S2A_49MGM_20250923_0_L2A']}
for year,ids in pairs.items():
 j=json.loads((r/f'stac-{year}.json').read_text());rank=[]
 for ident in ids:
  s=next(x for x in j['features'] if x['id']==ident);path=r/(ident+'-SCL.tif')
  d=gdal.Translate(str(path),gdal.Open('/vsicurl/'+s['assets']['scl']['href']),projWin=box,projWinSRS='EPSG:4326',creationOptions=['COMPRESS=DEFLATE','TILED=YES']);a=d.ReadAsArray();d=None;fraction=float(np.isin(a,[4,5,6]).mean());rank.append((fraction,s));print(ident,'SCL valid',fraction,flush=True)
 frac,s=max(rank,key=lambda z:z[0]);print('selected',year,s['id'],frac,flush=True)
 (r/f'selected-{year}.json').write_text(json.dumps(s,indent=2))
 for k in ['green','swir16','red','blue','scl']:
  target=r/f'{year}-{k}.tif'
  if target.exists():continue
  d=gdal.Translate(str(target),gdal.Open('/vsicurl/'+s['assets'][k]['href']),projWin=box,projWinSRS='EPSG:4326',creationOptions=['COMPRESS=DEFLATE','TILED=YES']);d=None
  print(target.name,target.stat().st_size,flush=True)
