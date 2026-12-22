from pathlib import Path
from osgeo import gdal
import numpy as np,json,csv
r=Path(__file__).parent;gdal.UseExceptions()
ref=gdal.Open(str(r/'2020-red.tif'));gt=ref.GetGeoTransform();w,h=ref.RasterXSize,ref.RasterYSize;pr=ref.GetProjection()
bounds=[gt[0],gt[3]+gt[5]*h,gt[0]+gt[1]*w,gt[3]]
def align(y,k):
 ds=gdal.Warp('',str(r/f'{y}-{k}.tif'),format='MEM',dstSRS=pr,outputBounds=bounds,width=w,height=h,resampleAlg='near',dstNodata=0)
 return ds.ReadAsArray()
def raster(path,arr,dtype,nodata=None):
 if arr.ndim==2:arr=arr[None,:,:]
 dest=gdal.GetDriverByName('GTiff').Create(str(r/path),w,h,arr.shape[0],dtype,['COMPRESS=DEFLATE','TILED=YES']);dest.SetGeoTransform(gt);dest.SetProjection(pr)
 for i,v in enumerate(arr,1):
  band=dest.GetRasterBand(i);band.WriteArray(v)
  if nodata is not None:band.SetNoDataValue(nodata)
 dest=None
ys=[2020,2025];vs={};land={};ndvis={};summary={}
for y in ys:
 s=json.loads((r/f'selected-{y}.json').read_text());raw={k:align(y,k) for k in ['red','green','blue','nir','scl']};rho={};offsets={}
 for k in ['red','green','blue','nir']:
  b=s['assets'][k]['raster:bands'][0];offset=0.0 if s['properties'].get('earthsearch:boa_offset_applied') is True else b.get('offset',0)
  offsets[k]=offset;rho[k]=raw[k].astype(np.float32)*b['scale']+offset
 scl=raw['scl'];valid=np.isin(scl,[4,5,6])&(raw['red']!=0)&(raw['nir']!=0)&(rho['red']>=0)&(rho['nir']>=0)&((rho['red']+rho['nir'])>1e-6)
 vs[y]=valid;land[y]=valid&np.isin(scl,[4,5]);ndvi=np.full((h,w),-9999,dtype='float32');ndvi[valid]=(rho['nir'][valid]-rho['red'][valid])/(rho['nir'][valid]+rho['red'][valid]);ndvis[y]=ndvi
 rgb=[]
 for k in ['red','green','blue']:
  a=np.clip((rho[k]-.02)/.28,0,1);a=(255*np.power(a,1/1.5)).round().astype('uint8');a[raw[k]==0]=0;rgb.append(a)
 raster(f'RGB-{y}.tif',np.array(rgb),gdal.GDT_Byte)
 summary[str(y)]={'id':s['id'],'datetime':s['properties']['datetime'],'tile_cloud_pct':s['properties']['eo:cloud_cover'],'local_valid_pct':float(100*valid.mean()),'valid_count':int(valid.sum()),'land_count':int(land[y].sum()),'SCL_counts':{str(k):int(v) for k,v in zip(*np.unique(scl,return_counts=True))},'metadata_offset_applied':s['properties'].get('earthsearch:boa_offset_applied'),'reflectance_offsets':offsets}
common=land[2020]&land[2025];delta=np.full((h,w),-9999,dtype='float32')
delta[common]=ndvis[2025][common]-ndvis[2020][common]
for y in ys:
 arr=np.where(common,ndvis[y],-9999).astype('float32');raster(f'NDVI-{y}.tif',arr,gdal.GDT_Float32,-9999);summary[str(y)]['common_land_median_ndvi']=float(np.median(arr[common]))
raster('NDVI-difference.tif',delta,gdal.GDT_Float32,-9999)
cat=np.zeros((h,w),dtype='uint8');cat[common]=2;cat[common&(delta < -.10)]=1;cat[common&(delta > .10)]=3;raster('NDVI-change-class.tif',cat,gdal.GDT_Byte,0)
roi_common_pct=float(100*common.mean());summary['comparison']={'total_pixels':w*h,'pixel_size_m':abs(gt[1]),'common_land_valid_count':int(common.sum()),'common_land_valid_pct_full_roi':roi_common_pct,'common_land_pct_union_land':float(100*common.sum()/(land[2020]|land[2025]).sum()),'median_pixel_delta':float(np.median(delta[common])),'class_counts':{str(k):int((cat==k).sum()) for k in [1,2,3]},'class_pct':{str(k):float(100*(cat==k).sum()/common.sum()) for k in [1,2,3]},'classes':{'1':'delta < -0.10','2':'-0.10 <= delta <= 0.10','3':'delta > 0.10'},'ROI_WGS84':[119.84,-8.53,119.92,-8.44],'method':'NDVI=(NIR-red)/(NIR+red). Same 10m UTM grid; nearest-neighbor SCL. Paired land pixels SCL 4 or 5 both dates and valid reflectances, SCL20 m resampled. Excluded water/cloud/shadow and unclassified, invalid and zero-denominator pixels. No causal or permanent-change interpretation.'}
(r/'Ringkasan.json').write_text(json.dumps(summary,indent=2))
with (r/'Ringkasan.csv').open('w',newline='') as f:
 cw=csv.writer(f);cw.writerow(['date_or_comparison','indicator','value']);[cw.writerow([k,a,b]) for k,v in summary.items() for a,b in v.items()]
print(json.dumps(summary,indent=2))
