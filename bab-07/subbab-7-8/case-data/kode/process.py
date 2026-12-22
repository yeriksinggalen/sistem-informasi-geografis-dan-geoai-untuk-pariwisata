"""Reproduce 20 m comparison from the archived original COG crops. GDAL+NumPy."""
from pathlib import Path
import json,csv
import numpy as np
from osgeo import gdal,osr
r=Path(__file__).resolve().parent;gdal.UseExceptions();out=r/'hasil';out.mkdir(exist_ok=True)
ref=gdal.Open(str(r/'2020-swir16.tif'));gt=ref.GetGeoTransform();prj=ref.GetProjection();H=500;W=549;nd=-9999
def write(name,a,kind=gdal.GDT_Float32,nodata=nd):
 d=gdal.GetDriverByName('GTiff').Create(str(out/(name+'.tif')),W,H,1,kind,options=['COMPRESS=DEFLATE','TILED=YES']);d.SetGeoTransform(gt);d.SetProjection(prj); b=d.GetRasterBand(1);b.SetNoDataValue(nodata);b.WriteArray(a);d=None
def band(y,k):
 s=json.load(open(r/f'selected-{y}.json')); rb=s['assets'][k]['raster:bands'][0];ds=gdal.Open(str(r/f'{y}-{k}.tif'));d=ds.ReadAsArray();scale=float(rb['scale']);flag=s['properties']['earthsearch:boa_offset_applied'];offset=0 if flag else float(rb['offset'])
 if ds.RasterXSize==1099:
  dd=d[:2*H,:2*W].reshape(H,2,W,2);valid=(dd!=0).all(axis=(1,3));v=dd.mean(axis=(1,3))*scale+offset
 else:
  assert ds.RasterXSize==550 and ds.RasterYSize==500;dd=d[:H,:W];valid=dd!=0;v=dd*scale+offset
 assert ds.GetGeoTransform()[0]==gt[0] and ds.GetGeoTransform()[3]==gt[3]
 return v,valid,dict(scale=scale,stac_offset=rb['offset'],applied_offset=offset,boa_offset_applied=flag,dn_lt1000=int(((d>0)&(d<1000)).sum()),dn_nonzero=int((d>0).sum()))
sets={};sclhist={};meta={}
for y in (2020,2025):
 scl=gdal.Open(str(r/f'{y}-scl.tif')).ReadAsArray()[:H,:W];valid=np.isin(scl,[4,5,6]);arr={};meta[y]={}
 for k in ['red','green','blue','nir','swir16']:
  arr[k],v,meta[y][k]=band(y,k);valid&=v
 valid&=((arr['nir']+arr['red'])>0)&((arr['green']+arr['swir16'])>0)
 with np.errstate(divide='ignore',invalid='ignore'):
  ndvi=(arr['nir']-arr['red'])/(arr['nir']+arr['red']);mndwi=(arr['green']-arr['swir16'])/(arr['green']+arr['swir16'])
 sets[y]=valid,ndvi,mndwi,arr
 sclhist[y]={int(k):int(v) for k,v in zip(*np.unique(scl,return_counts=True))}
common=sets[2020][0]&sets[2025][0];write('Mask-bersama',np.where(common,1,0),gdal.GDT_Byte,0)
# Official SISParnas pin and explicitly analytical neighbourhood, not island boundary.
a=osr.SpatialReference();a.ImportFromEPSG(4326);a.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);b=osr.SpatialReference();b.ImportFromEPSG(32749);b.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
x,y,_=osr.CoordinateTransformation(a,b).TransformPoint(112.8699226,-7.5661922)
xx=gt[0]+(np.arange(W)+.5)*20;yy=gt[3]-(np.arange(H)+.5)*20
circle=((xx[None,:]-x)**2+(yy[:,None]-y)**2)<=1500**2
stats=[]
for yr in (2020,2025):
 valid,ndvi,mndwi,arr=sets[yr]
 for name,val,edges in [('NDVI',ndvi,[0,.2,.4,.6]),('MNDWI',mndwi,[-.5,0,.5])]:
  write(f'{name}-{yr}',np.where(common,val,nd).astype('float32'));write(f'{name}-{yr}-kelas',np.where(common,np.digitize(val,edges)+1,0),gdal.GDT_Byte,0)
  for reg,mask in [('Seluruh cakupan',np.ones_like(common)),('Radius 1,5 km dari pin SISParnas',circle)]:
   v=val[common&mask];stats.append(dict(year=yr,area=reg,index=name,valid_pixels=int(len(v)),total_pixels=int(mask.sum()),valid_pct=round(100*len(v)/mask.sum(),4),median=float(np.median(v)),mean=float(np.mean(v)),p10=float(np.quantile(v,.1)),p90=float(np.quantile(v,.9)),threshold=0.4 if name=='NDVI' else 0.0,above_pct=float((v>(.4 if name=='NDVI' else 0)).mean()*100)))
 # same RGB stretch, explicit mask both dates plus consistent gamma
 rgb=np.stack([np.clip(np.power(np.clip(arr[k]/.18,0,1),.72)*255,1,255).astype('uint8') for k in ['red','green','blue']]);rgb[:,~common]=0
 d=gdal.GetDriverByName('GTiff').Create(str(out/f'RGB-{yr}.tif'),W,H,3,gdal.GDT_Byte,options=['COMPRESS=DEFLATE','TILED=YES']);d.SetGeoTransform(gt);d.SetProjection(prj)
 for i in range(3):bb=d.GetRasterBand(i+1);bb.SetNoDataValue(0);bb.SetColorInterpretation([gdal.GCI_RedBand,gdal.GCI_GreenBand,gdal.GCI_BlueBand][i]);bb.WriteArray(rgb[i])
 d=None
for n,k in [('NDVI',1),('MNDWI',2)]:
 dif=sets[2025][k]-sets[2020][k];write(f'Delta-{n}',np.where(common,dif,nd).astype('float32'))
 for label,mask in [('Seluruh cakupan',np.ones_like(common)),('Radius 1,5 km dari pin SISParnas',circle)]:
  vv=dif[common&mask];stats.append(dict(year='2025 minus 2020',area=label,index=n,valid_pixels=int(len(vv)),total_pixels=int(mask.sum()),valid_pct=round(100*len(vv)/mask.sum(),4),median=float(np.median(vv)),mean=float(np.mean(vv)),p10=float(np.quantile(vv,.1)),p90=float(np.quantile(vv,.9)),threshold='',above_pct=''))
with open(out/'Ringkasan.csv','w') as f:
 wr=csv.DictWriter(f,fieldnames=list(stats[0]));wr.writeheader();wr.writerows(stats)
obj=dict(grid=dict(crs='EPSG:32749',cell_m=20,width=W,height=H,geotransform=gt,extent_area_km2=W*H*400/1e6),mask_scl_retained=[4,5,6],common_valid_count=int(common.sum()),common_valid_pct=float(common.mean()*100),per_scene_valid={str(y):int(sets[y][0].sum()) for y in sets},scl_hist=sclhist,reflectance=meta,pin=dict(lon=112.8699226,lat=-7.5661922,source='https://sisparnas.kemenpar.go.id/p/38724',verification='listed, not yet verified by local tourism office; pin from linked Google Maps'),statistics=stats)
(out/'Ringkasan.json').write_text(json.dumps(obj,indent=2));print('common',obj['common_valid_pct']);print(*stats,sep='\n')
