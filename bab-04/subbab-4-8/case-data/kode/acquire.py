import json
from pathlib import Path
from osgeo import gdal
r=Path(__file__).parent
j=json.loads((r/'stac-search.json').read_text())
s=next(x for x in j['features'] if x['id']=='S2B_47NMC_20250818_0_L2A')
(r/'selected-scene.json').write_text(json.dumps(s,indent=2))
gdal.UseExceptions(); gdal.SetConfigOption('GDAL_HTTP_TIMEOUT','35');gdal.SetConfigOption('GDAL_DISABLE_READDIR_ON_OPEN','EMPTY_DIR');gdal.SetConfigOption('CPL_VSIL_CURL_ALLOWED_EXTENSIONS','.tif')
# crop exact WGS84 selected area, native CRS retained by Translate for each band.
for k in ['red','green','blue','nir','scl']:
 a=s['assets'][k];url=a['href'];target=r/(k+'.tif')
 if target.exists():continue
 src=gdal.Open('/vsicurl/'+url)
 print(k,src.RasterXSize,src.RasterYSize,flush=True)
 out=gdal.Translate(str(target),src,projWin=[98.87,2.70,99.00,2.59],projWinSRS='EPSG:4326',creationOptions=['COMPRESS=DEFLATE','TILED=YES'])
 out=None;src=None
 print(target,target.stat().st_size,flush=True)
