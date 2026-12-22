from pathlib import Path
from osgeo import gdal
import numpy as np,json,csv
r=Path(__file__).parent;gdal.UseExceptions()
scene=json.loads((r/'selected-scene.json').read_text())
red=gdal.Open(str(r/'red.tif'));gt=red.GetGeoTransform();w,h=red.RasterXSize,red.RasterYSize;pr=red.GetProjection()
bounds=[gt[0],gt[3]+gt[5]*h,gt[0]+gt[1]*w,gt[3]]
def align(k):
 ds=gdal.Warp('',str(r/(k+'.tif')),format='MEM',dstSRS=pr,outputBounds=bounds,width=w,height=h,resampleAlg='near')
 return ds.ReadAsArray()
raw={k:align(k) for k in ['red','green','blue','nir','scl']}
rho={}
for k in ['red','green','blue','nir']:
 band=scene['assets'][k]['raster:bands'][0];offset=0.0 if scene['properties'].get('earthsearch:boa_offset_applied') is True else band['offset'];rho[k]=raw[k].astype(np.float32)*band['scale']+offset
scl=raw['scl']; valid=np.isin(scl,[4,5,6]) & (raw['red']!=0)&(raw['nir']!=0)&(rho['red']>=0)&(rho['nir']>=0)&((rho['red']+rho['nir'])>1e-6)
ndvi=np.full((h,w),-9999,dtype='float32');ndvi[valid]=(rho['nir'][valid]-rho['red'][valid])/(rho['nir'][valid]+rho['red'][valid])
def raster(path,arr,dtype,nodata=None):
 if arr.ndim==2:arr=arr[None,:,:]
 dest=gdal.GetDriverByName('GTiff').Create(str(r/path),w,h,arr.shape[0],dtype,['COMPRESS=DEFLATE','TILED=YES']);dest.SetGeoTransform(gt);dest.SetProjection(pr)
 for i,v in enumerate(arr,1):
  b=dest.GetRasterBand(i);b.WriteArray(v)
  if nodata is not None:b.SetNoDataValue(nodata)
 dest=None
raster('NDVI.tif',ndvi,gdal.GDT_Float32,-9999)
# gamma-corrected display stretch for natural-color illustration only; raw band TIFFs retained
rgb=[]
for k in ['red','green','blue']:
 a=np.clip((rho[k]-.02)/.28,0,1); a=(255*np.power(a,1/1.5)).round().astype('uint8'); a[raw[k]==0]=0;rgb.append(a)
raster('True-Color.tif',np.array(rgb),gdal.GDT_Byte)
def stats(mask):
 vals=ndvi[mask];return {'n':int(vals.size),'mean':float(vals.mean()) if vals.size else None,'median':float(np.median(vals)) if vals.size else None}
summ={'scene_id':scene['id'],'scene_datetime':scene['properties']['datetime'],'tile_cloud_pct':scene['properties']['eo:cloud_cover'],'roi_west_south_east_north':[98.87,2.59,99.00,2.70],'pixel_size_m':10,'earthsearch_boa_offset_applied':scene['properties'].get('earthsearch:boa_offset_applied'),'effective_reflectance_offset':0.0 if scene['properties'].get('earthsearch:boa_offset_applied') is True else scene['assets']['red']['raster:bands'][0]['offset'],'pixel_count':w*h,'valid_count':int(valid.sum()),'valid_pct':float(100*valid.mean()),'land_scl_4_5':stats(valid&np.isin(scl,[4,5])),'water_scl_6':stats(valid&(scl==6)),'notes':'Single acquisition; valid SCL classes 4,5,6 with nonnegative reflectance and positive denominator; no trend or field-validated land cover inferred'}
(r/'NDVI-summary.json').write_text(json.dumps(summ,indent=2))
with (r/'NDVI-summary.csv').open('w',newline='') as f:
 wr=csv.writer(f);wr.writerow(['metric','value']);wr.writerows((k,v) for k,v in summ.items() if not isinstance(v,dict));wr.writerow(['median_ndvi_land',summ['land_scl_4_5']['median']]);wr.writerow(['median_ndvi_water',summ['water_scl_6']['median']])
print(summ)
