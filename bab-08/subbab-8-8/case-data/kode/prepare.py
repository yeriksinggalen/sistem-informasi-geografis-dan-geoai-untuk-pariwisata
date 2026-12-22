from pathlib import Path
import json,numpy as np
from osgeo import gdal
r=Path(__file__).resolve().parent;out=r/'hasil';out.mkdir(exist_ok=True);gdal.UseExceptions()
keys=['blue','green','red','nir','swir16','swir22']
src={k:gdal.Open(str(r/f'S2-{k}.tif')) for k in keys+['scl']}
ref=src['scl'];G=ref.GetGeoTransform();S=ref.GetProjection()
bounds=[(ds.GetGeoTransform()[0],ds.GetGeoTransform()[3]+ds.RasterYSize*ds.GetGeoTransform()[5],ds.GetGeoTransform()[0]+ds.RasterXSize*ds.GetGeoTransform()[1],ds.GetGeoTransform()[3]) for ds in src.values()]
x0=max(x[0] for x in bounds);y0=max(x[1] for x in bounds);x1=min(x[2] for x in bounds);y1=min(x[3] for x in bounds)
x0=G[0]+np.ceil((x0-G[0])/20)*20;x1=G[0]+np.floor((x1-G[0])/20)*20;y0=G[3]+np.ceil((y0-G[3])/20)*20;y1=G[3]+np.floor((y1-G[3])/20)*20
W=int((x1-x0)/20);H=int((y1-y0)/20);gt=(float(x0),20.,0.,float(y1),0.,-20.)
extent=[float(v) for v in (x0,y0,x1,y1)]
def warped(ds,alg='near',nodata=0,typ=gdal.GDT_Float32,srcnd=None):
 return gdal.Warp('',ds,format='MEM',dstSRS='EPSG:32749',outputBounds=extent,xRes=20,yRes=20,resampleAlg=alg,srcNodata=srcnd,dstNodata=nodata,outputType=typ).ReadAsArray()
def write(name,a,typ=gdal.GDT_Byte,nodata=0):
 d=gdal.GetDriverByName('GTiff').Create(str(out/(name+'.tif')),W,H,1,typ,options=['COMPRESS=DEFLATE','TILED=YES']);d.SetGeoTransform(gt);d.SetProjection(S);b=d.GetRasterBand(1);b.SetNoDataValue(nodata);b.WriteArray(a);d=None
st=json.load(open(r/'selected.json'));offset_already=st['properties'].get('earthsearch:boa_offset_applied',False);features={};meta={};scl=warped(src['scl'],typ=gdal.GDT_Byte);mask=np.isin(scl,[4,5,6])
for k in keys:
 d=src[k]; rb=st['assets'][k]['raster:bands'][0]; scale=float(rb['scale']);off=0.0 if offset_already else float(rb.get('offset',0)); raw=d.ReadAsArray()
 dn=warped(d,alg='average',srcnd=0);valid=dn>0
 # Verify full contributor coverage (0 in raw becomes indicator 0) and not just average of valid neighbors.
 m=gdal.GetDriverByName('MEM').Create('',d.RasterXSize,d.RasterYSize,1,gdal.GDT_Byte);m.SetGeoTransform(d.GetGeoTransform());m.SetProjection(d.GetProjection());m.GetRasterBand(1).WriteArray((raw>0).astype('uint8'))
 frac=warped(m,alg='average',srcnd=None,typ=gdal.GDT_Float32);valid&=frac>=.999
 v=dn*scale+off;mask&=valid&np.isfinite(v);features[k]=v
 meta[k]=dict(scale=scale,stac_offset=rb.get('offset'),used_offset=off,flag=offset_already,dn_lt1000=int(((raw>0)&(raw<1000)).sum()),dn_nonzero=int((raw>0).sum()))
def ratio(a,b):
 with np.errstate(divide='ignore',invalid='ignore'):return np.divide(a-b,a+b,out=np.zeros_like(a),where=(a+b)!=0)
features['ndvi']=ratio(features['nir'],features['red']);features['ndbi']=ratio(features['swir16'],features['nir']);features['mndwi']=ratio(features['green'],features['swir16']);mask&=np.isfinite(np.stack(list(features.values()))).all(axis=0)
wc_ds=gdal.Open(str(r/'WorldCover-source.tif'));wc=warped(wc_ds,alg='mode',typ=gdal.GDT_Byte,srcnd=0)
# five classes: tree, shrubs+grass, cropland, built, bare. No other label classes used in this limited example.
mapping={10:1,20:2,30:2,40:3,50:4,60:5}
labels=np.zeros_like(wc)
for old,new in mapping.items():labels[wc==old]=new
# A valid labeled pixel is needed for training/assessment. Unmapped reference pixels remain explicitly unclassified.
elig=mask&(labels>0)
write('WorldCover-asli-grid20m',wc);write('Referensi-kelompok',np.where(elig,labels,0));write('Mask-valid-spektral',mask.astype('uint8'));write('Mask-valid-referensi',elig.astype('uint8'))
np.savez_compressed(out/'features.npz',X=np.stack(list(features.values()),axis=-1).astype('float32'),labels=labels,valid=elig,spectral_mask=mask)
# RGB standardized stretch, no statistical dependence on label
rgb=np.stack([np.clip(np.power(np.clip(features[k]/.22,0,1),.7)*255,1,255).astype('uint8') for k in ['red','green','blue']]);rgb[:,~mask]=0
d=gdal.GetDriverByName('GTiff').Create(str(out/'RGB.tif'),W,H,3,gdal.GDT_Byte,options=['COMPRESS=DEFLATE','TILED=YES']);d.SetGeoTransform(gt);d.SetProjection(S)
for i in range(3):b=d.GetRasterBand(i+1);b.SetNoDataValue(0);b.SetColorInterpretation([gdal.GCI_RedBand,gdal.GCI_GreenBand,gdal.GCI_BlueBand][i]);b.WriteArray(rgb[i])
d=None
meta=dict(width=W,height=H,extent=extent,geotransform=gt,epsg=32749,cell_m=20,scene=st['id'],datetime=st['properties']['datetime'],scl_retained=[4,5,6],spectral_pixels=int(mask.sum()),eligible_pixels=int(elig.sum()),all_pixels=W*H,worldcover_hist={int(k):int(v) for k,v in zip(*np.unique(wc,return_counts=True))},eligible_hist={int(k):int(v) for k,v in zip(*np.unique(labels[elig],return_counts=True))},features=list(features),radiometry=meta)
(out/'Preparation.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2))
